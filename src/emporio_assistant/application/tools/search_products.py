"""Busca determinística no catálogo."""

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from ...domain.models import Availability, Product, Promotion
from ...domain.pricing import availability, discounted_price, money, pix_price
from ...domain.text import normalize, search_tokens
from ..context import TurnContext
from ..ports import CatalogRepository

_STOPWORDS = {"a", "o", "de", "da", "do", "e", "em", "um", "uma", "para", "com"}


class SearchProducts:
    def __init__(self, catalog: CatalogRepository) -> None:
        self._catalog = catalog

    def __call__(self, arguments: Mapping[str, Any], context: TurnContext) -> dict[str, Any]:
        categories = {category.category_id: category.name for category in self._catalog.categories()}
        promotions = {p.product_id: p for p in self._catalog.promotions() if p.is_active}
        max_price = arguments.get("max_price_brl")

        matches = []
        for product in self._catalog.products().values():
            category = categories[product.category_id]
            promotion = promotions.get(product.product_id)
            final = _final_price(product, promotion)
            if arguments.get("category") not in (None, category):
                continue
            if "query" in arguments and not _matches(arguments["query"], product.name, category):
                continue
            if max_price is not None and final > Decimal(str(max_price)):
                continue
            if arguments.get("only_available") and availability(product) is not Availability.AVAILABLE:
                continue
            if arguments.get("only_promotions") and promotion is None:
                continue
            matches.append((final, product.product_id, product, category, promotion))

        matches.sort(key=lambda match: match[:2])
        limit = arguments.get("limit", 20)
        items = [
            _item(product, category, promotion) for _, _, product, category, promotion in matches[:limit]
        ]
        notes = []
        if not matches:
            notes.append("Nenhum produto do catálogo atende a esses filtros.")
        elif len(matches) > len(items):
            notes.append(f"Há {len(matches)} resultados; apenas {len(items)} estão listados.")
        return {"total_matches": len(matches), "items": items, "notes": notes}


def _matches(query: str, name: str, category: str) -> bool:
    """Todas as palavras no nome ou na categoria, ou o modelo escrito sem separadores."""
    wanted = [token for token in search_tokens(query) if token not in _STOPWORDS]
    available = set(search_tokens(f"{name} {category}"))
    if wanted and all(token in available for token in wanted):
        return True
    compact = normalize(query).replace(" ", "")
    return len(compact) >= 3 and compact in normalize(name).replace(" ", "")


def _final_price(product: Product, promotion: Promotion | None) -> Decimal:
    if promotion is None:
        return money(product.price_brl)
    return discounted_price(product.price_brl, promotion.discount_percent)


def _item(product: Product, category: str, promotion: Promotion | None) -> dict[str, Any]:
    state = availability(product)
    pix = pix_price(product.price_brl) if state is Availability.AVAILABLE and promotion is None else None
    offer = None
    if promotion is not None:
        offer = {
            "discount_percent": float(promotion.discount_percent),
            "original_price_brl": float(money(product.price_brl)),
            "promotional_price_brl": float(_final_price(product, promotion)),
            "description": promotion.description,
        }
    return {
        "product_id": product.product_id,
        "name": product.name,
        "category": category,
        "price_brl": float(money(product.price_brl)),
        "pix_price_brl": None if pix is None else float(pix),
        "availability": state.value,
        "stock_quantity": product.stock_quantity,
        "promotion": offer,
        "specs": dict(product.specs),
        # Descrição inconsistente não chega ao modelo.
        "description": None if product.data_warnings else product.description,
        "data_warnings": list(product.data_warnings),
        "source_ref": f"product:{product.product_id}",
    }
