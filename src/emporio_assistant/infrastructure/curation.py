"""Camada Silver: aplica ``data/curated`` sobre o Bronze, valida e relata a qualidade.

Erro estrutural (arquivo, coluna, tipo, ID, referência ou correção que não confere) interrompe
a carga com ``DataUnavailable``. Regra de consistência violada vira apenas aviso no relatório.
"""

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

from ..application.ports import CatalogRepository, DataUnavailable, OrderRepository
from ..domain.models import (
    Category,
    Customer,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    ProductStatus,
    Promotion,
    PurchaseChannel,
)
from ..domain.pricing import installment_count, installment_within_minimum, money, order_warnings
from ..domain.text import normalize
from .csv_source import Row, read_csv
from .repositories import InMemoryCatalogRepository, InMemoryOrderRepository

Tables = dict[str, list[Row]]

BRONZE_FILE = "desafio_tecnico_ai_eng - {}.csv"
# Só estas colunas são lidas: telefone, e-mail, cidade e notas nunca entram no sistema.
COLUMNS = {
    "categories": ("category_id", "name", "description"),
    "products": (
        "product_id",
        "price_brl",
        "name",
        "category_id",
        "description",
        "stock_quantity",
        "status",
        "specs",
        "created_at",
    ),
    "customers": ("customer_id", "name"),
    "orders": (
        "order_id",
        "customer_id",
        "order_date",
        "status",
        "total_brl",
        "payment_method",
        "tracking_code",
        "estimated_delivery",
    ),
    "order_items": ("order_id", "quantity", "product_id"),
    "promotions": ("promotion_id", "product_id", "discount_percent", "description", "is_active"),
}
# Arquivos obrigatórios; só com o cabeçalho, não acrescentam nada.
ADDITIONS = {
    "categories": "categories_added.csv",
    "promotions": "promotions_added.csv",
    "products": "products_added.csv",
    "orders": "orders_added.csv",
    "order_items": "order_items_added.csv",
}
DELIVERY_COLUMNS = ("order_id", "purchase_channel", "delivered_at")
CORRECTION_COLUMNS = ("table", "record_id", "field", "original_value", "new_value", "reason")
CORRECTABLE_IDS = {"products": "product_id", "orders": "order_id"}
PAYMENT_METHOD = re.compile(r"pix|debit|boleto|credit_([1-9]|1[0-2])x")

BRANDS = (
    "crafter",
    "eagle",
    "fender",
    "gibson",
    "giannini",
    "ibanez",
    "kala",
    "kalani",
    "korg",
    "martin",
    "michael",
    "music man",
    "nord",
    "ohana",
    "pearl",
    "prs",
    "roland",
    "rozini",
    "shelby",
    "tagima",
    "takamine",
    "tama",
    "taylor",
    "weril",
    "yamaha",
)
# Nomes de modelo que identificam a marca mesmo sem citá-la.
MODEL_BRANDS = {"jazz bass": "fender", "precision": "fender"}

# Achado: (o que foi encontrado no Bronze, o que acontece no Silver). Ver docs/data-medallion.md.
FINDING_TEXTS = {
    "Q01": ("categorias sem produtos", "completadas com produtos sintéticos"),
    "Q02": ("produtos ativos sem estoque", "mantido: aparecem como sem estoque"),
    "Q03": ("produtos descontinuados", "mantido: nunca oferecidos como disponíveis"),
    "Q04": ("produtos 'em breve' com estoque", "status corrigido para ativo"),
    "Q05": ("descrições que citam outra marca", "descrições reescritas"),
    "Q06": ("pedidos com total diferente da soma dos itens", "totais corrigidos"),
    "Q07": ("pedidos com produto que não está à venda", "resolvido pela correção de status (Q04)"),
    "Q08": ("pedidos no PIX sem o desconto de 5%", "totais corrigidos"),
    "Q09": ("pedidos com parcela abaixo do mínimo", "corrigidos para 3x"),
    "Q10": ("promoções sem vigência", "mantido: vale o campo is_active"),
    "Q11": ("pedidos sem canal de compra e data de recebimento", "completados com dados sintéticos"),
    "Q12": ("datas de pedidos distribuídas em vários meses", "mantido: data de referência configurável"),
}
WARNING_TEXTS = {
    "name_description_mismatch": "a descrição cita uma marca diferente da do nome",
    "total_differs_from_items": "total diferente do esperado pelos itens",
    "item_not_on_sale": "contém item que não está à venda",
    "installment_below_minimum": "parcela abaixo do mínimo",
}


@dataclass(frozen=True)
class Correction:
    table: str
    record_id: str
    field: str
    original_value: str
    new_value: str


@dataclass(frozen=True)
class Records:
    """Registros já convertidos e validados, indexados pelo ID."""

    categories: dict[int, Category]
    products: dict[int, Product]
    customers: dict[int, Customer]
    orders: dict[int, Order]
    promotions: dict[int, Promotion]
    orders_with_delivery: frozenset[int]


@dataclass(frozen=True)
class Finding:
    code: str
    description: str
    treatment: str
    record_ids: tuple[int, ...]

    def line(self) -> str:
        count = len(self.record_ids)
        ids = ", ".join(map(str, self.record_ids)) if count <= 10 else f"{count} registros"
        return f"{self.code}, {self.description} ({ids}). Tratamento: {self.treatment}."


@dataclass(frozen=True)
class QualityReport:
    """``errors`` fica vazio em uma carga concluída: erro bloqueante vira ``DataUnavailable``."""

    findings: tuple[Finding, ...]
    warnings: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
    overview: str = ""

    def lines(self) -> list[str]:
        return [
            "Relatório de qualidade dos dados",
            self.overview,
            f"Erros bloqueantes: {len(self.errors)}",
            *(f"Erro: {error}" for error in self.errors),
            f"Avisos: {len(self.warnings)}",
            *(f"Aviso: {warning}" for warning in self.warnings),
            f"Achados nos arquivos originais: {len(self.findings)}",
            *(finding.line() for finding in self.findings),
        ]


@dataclass(frozen=True)
class Dataset:
    catalog: CatalogRepository
    orders: OrderRepository
    report: QualityReport


def load_dataset(data_dir: Path) -> Dataset:
    bronze = read_bronze(data_dir)
    findings = find_issues(build_records(bronze))
    silver = build_silver(bronze, data_dir / "curated")
    report = QualityReport(findings, consistency_warnings(silver), overview=_overview(silver))
    catalog = InMemoryCatalogRepository(
        silver.categories.values(), silver.products.values(), silver.promotions.values()
    )
    orders = InMemoryOrderRepository(silver.customers.values(), silver.orders.values())
    return Dataset(catalog, orders, report)


def read_bronze(data_dir: Path) -> Tables:
    return {
        table: read_csv(data_dir / BRONZE_FILE.format(table), columns) for table, columns in COLUMNS.items()
    }


def read_corrections(curated_dir: Path) -> list[Correction]:
    rows = read_csv(curated_dir / "corrections.csv", CORRECTION_COLUMNS)
    return [
        Correction(
            row.text("table"),
            row.text("record_id"),
            row.text("field"),
            row.text("original_value"),
            row.values["new_value"],
        )
        for row in rows
    ]


def apply_corrections(bronze: Tables, corrections: Sequence[Correction]) -> Tables:
    """Corrige produtos e pedidos. As linhas ``policy`` são aplicadas em ``policy_index``."""
    tables = {table: list(rows) for table, rows in bronze.items()}
    applied = set()
    for correction in corrections:
        if correction.table == "policy":
            continue
        target = f"{correction.table} {correction.record_id}, campo {correction.field}"
        id_column = CORRECTABLE_IDS.get(correction.table)
        if id_column is None or correction.field not in COLUMNS[correction.table]:
            raise DataUnavailable(f"corrections.csv: tabela ou campo desconhecido ({target}).")
        if correction.field == id_column:
            raise DataUnavailable(f"corrections.csv: o ID não pode ser corrigido ({target}).")
        matches = [
            index
            for index, row in enumerate(bronze[correction.table])
            if row.values[id_column] == correction.record_id
        ]
        if not matches:
            raise DataUnavailable(f"corrections.csv: registro não encontrado ({target}).")
        index = matches[0]
        if bronze[correction.table][index].values[correction.field] != correction.original_value:
            raise DataUnavailable(f"corrections.csv: valor original não confere ({target}).")
        if target in applied:
            raise DataUnavailable(f"corrections.csv: correção repetida ({target}).")
        applied.add(target)
        row = tables[correction.table][index]
        tables[correction.table][index] = row.replace(correction.field, correction.new_value)
    return tables


def build_silver(bronze: Tables, curated_dir: Path) -> Records:
    tables = apply_corrections(bronze, read_corrections(curated_dir))
    for table, file_name in ADDITIONS.items():
        tables[table] += read_csv(curated_dir / file_name, COLUMNS[table])
    delivery = read_csv(curated_dir / "order_delivery.csv", DELIVERY_COLUMNS)
    return build_records(tables, delivery)


def build_records(tables: Tables, delivery_rows: list[Row] | None = None) -> Records:
    """Converte e valida as linhas. ``delivery_rows=None`` representa o Bronze."""
    categories = _categories(tables["categories"])
    products = _by_id(tables["products"], "product_id", lambda row: _product(row, categories))
    customers = _by_id(
        tables["customers"],
        "customer_id",
        lambda row: Customer(row.integer("customer_id"), row.text("name")),
    )
    promotions = _by_id(tables["promotions"], "promotion_id", lambda row: _promotion(row, products))
    order_rows = _by_id(tables["orders"], "order_id", lambda row: row)
    items = _order_items(tables["order_items"], order_rows, products)
    delivery = _delivery(delivery_rows or [], order_rows)

    orders = {}
    for order_id, row in order_rows.items():
        if delivery_rows is None:
            # O Bronze não registra canal nem recebimento (Q11): usamos valores neutros.
            channel, delivered_at = PurchaseChannel.ONLINE, None
        elif order_id in delivery:
            channel, delivered_at = delivery[order_id]
        else:
            raise row.error("order_id", "pedido sem linha em order_delivery.csv")
        payment_method = row.text("payment_method")
        if not PAYMENT_METHOD.fullmatch(payment_method):
            raise row.error("payment_method", "forma de pagamento desconhecida")
        orders[order_id] = Order(
            order_id=order_id,
            customer_id=_reference(row, "customer_id", customers),
            order_date=row.calendar_date("order_date"),
            status=row.choice("status", OrderStatus),
            total_brl=row.decimal("total_brl"),
            payment_method=payment_method,
            tracking_code=row.optional_text("tracking_code"),
            estimated_delivery=row.optional_date("estimated_delivery"),
            purchase_channel=channel,
            delivered_at=delivered_at,
            items=tuple(items.get(order_id, ())),
        )
    return Records(categories, products, customers, orders, promotions, frozenset(delivery))


def mentioned_brands(text: str) -> set[str]:
    padded = f" {normalize(text)} "
    brands = {brand for brand in BRANDS if f" {brand} " in padded}
    return brands | {brand for model, brand in MODEL_BRANDS.items() if f" {model} " in padded}


def find_issues(records: Records) -> tuple[Finding, ...]:
    """Achados Q01 a Q12; serve para o Bronze (detectar) e para o Silver (conferir)."""
    products = records.products.values()
    orders = records.orders.values()
    order_codes = {order.order_id: order_warnings(order, records.products) for order in orders}
    pix_without_discount = {
        order.order_id
        for order in orders
        if order.payment_method == "pix" and money(order.total_brl) == _gross_total(order, records.products)
    }
    found = {
        "Q01": set(records.categories) - {product.category_id for product in products},
        "Q02": {p.product_id for p in products if p.status is ProductStatus.ACTIVE and p.stock_quantity == 0},
        "Q03": {p.product_id for p in products if p.status is ProductStatus.DISCONTINUED},
        "Q04": {
            p.product_id for p in products if p.status is ProductStatus.COMING_SOON and p.stock_quantity > 0
        },
        "Q05": {p.product_id for p in products if "name_description_mismatch" in p.data_warnings},
        "Q06": {order_id for order_id, codes in order_codes.items() if "total_differs_from_items" in codes}
        - pix_without_discount,
        "Q07": {order_id for order_id, codes in order_codes.items() if "item_not_on_sale" in codes},
        "Q08": pix_without_discount,
        "Q09": {order.order_id for order in orders if _installment_below_minimum(order)},
        # O arquivo de promoções não tem colunas de vigência: vale para todas.
        "Q10": set(records.promotions),
        "Q11": set(records.orders) - records.orders_with_delivery,
        "Q12": set(records.orders),
    }
    return tuple(
        Finding(code, *FINDING_TEXTS[code], tuple(sorted(record_ids)))
        for code, record_ids in found.items()
        if record_ids
    )


def consistency_warnings(records: Records) -> tuple[str, ...]:
    warnings = [
        f"Produto {product.product_id}: {WARNING_TEXTS[code]}."
        for product in records.products.values()
        for code in product.data_warnings
    ]
    for order in records.orders.values():
        codes = list(order_warnings(order, records.products))
        if _installment_below_minimum(order):
            codes.append("installment_below_minimum")
        warnings += [f"Pedido {order.order_id}: {WARNING_TEXTS[code]}." for code in codes]
    return tuple(warnings)


def _by_id[Record](rows: list[Row], column: str, parse: Callable[[Row], Record]) -> dict[int, Record]:
    records = {}
    for row in rows:
        record_id = row.integer(column, minimum=1)
        if record_id in records:
            raise row.error(column, "ID duplicado")
        records[record_id] = parse(row)
    return records


def _categories(rows: list[Row]) -> dict[int, Category]:
    """Nomes repetidos são recusados: é pelo nome que o modelo escolhe a categoria."""
    names: set[str] = set()

    def parse(row: Row) -> Category:
        name = row.text("name")
        if normalize(name) in names:
            raise row.error("name", "nome de categoria repetido")
        names.add(normalize(name))
        return Category(row.integer("category_id"), name, row.optional_text("description"))

    return _by_id(rows, "category_id", parse)


def _reference(row: Row, column: str, targets: dict) -> int:
    record_id = row.integer(column, minimum=1)
    if record_id not in targets:
        raise row.error(column, "referência a um registro que não existe")
    return record_id


def _product(row: Row, categories: dict[int, Category]) -> Product:
    name = row.text("name")
    description = row.optional_text("description")
    row.calendar_date("created_at")  # validada, mas não faz parte do domínio
    name_brands = mentioned_brands(name)
    mismatch = bool(name_brands and mentioned_brands(description or "") - name_brands)
    return Product(
        product_id=row.integer("product_id"),
        name=name,
        category_id=_reference(row, "category_id", categories),
        price_brl=row.decimal("price_brl"),
        stock_quantity=row.integer("stock_quantity"),
        status=row.choice("status", ProductStatus),
        description=description,
        specs=row.string_map("specs"),
        data_warnings=("name_description_mismatch",) if mismatch else (),
    )


def _promotion(row: Row, products: dict[int, Product]) -> Promotion:
    percent = row.decimal("discount_percent")
    if percent > 100:
        raise row.error("discount_percent", "desconto maior que 100%")
    return Promotion(
        promotion_id=row.integer("promotion_id"),
        product_id=_reference(row, "product_id", products),
        discount_percent=percent,
        description=row.text("description"),
        is_active=row.flag("is_active"),
    )


def _order_items(
    rows: list[Row], orders: dict[int, Row], products: dict[int, Product]
) -> dict[int, list[OrderItem]]:
    items: dict[int, list[OrderItem]] = {}
    for row in rows:
        order_id = _reference(row, "order_id", orders)
        item = OrderItem(_reference(row, "product_id", products), row.integer("quantity", minimum=1))
        order_items = items.setdefault(order_id, [])
        if any(other.product_id == item.product_id for other in order_items):
            raise row.error("product_id", "item duplicado no pedido")
        order_items.append(item)
    return items


def _delivery(rows: list[Row], orders: dict[int, Row]) -> dict[int, tuple[PurchaseChannel, date | None]]:
    """ID do pedido para (canal da compra, data de recebimento)."""
    _by_id(rows, "order_id", lambda row: row)  # recusa pedido repetido
    return {
        _reference(row, "order_id", orders): (
            row.choice("purchase_channel", PurchaseChannel),
            row.optional_date("delivered_at"),
        )
        for row in rows
    }


def _gross_total(order: Order, products: dict[int, Product]) -> Decimal:
    return money(sum((products[i.product_id].price_brl * i.quantity for i in order.items), Decimal(0)))


def _installment_below_minimum(order: Order) -> bool:
    installments = installment_count(order.payment_method)
    return installments is not None and not installment_within_minimum(order.total_brl, installments)


def _overview(records: Records) -> str:
    statuses = [product.status for product in records.products.values()]
    items = sum(len(order.items) for order in records.orders.values())
    return (
        f"Dados tratados: {len(statuses)} produtos "
        f"({statuses.count(ProductStatus.ACTIVE)} ativos, "
        f"{statuses.count(ProductStatus.DISCONTINUED)} descontinuados, "
        f"{statuses.count(ProductStatus.COMING_SOON)} em breve), "
        f"{len(records.orders)} pedidos e {items} itens de pedido."
    )
