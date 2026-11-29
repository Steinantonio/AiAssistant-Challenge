"""Completa o contrato de ``search_products`` com as categorias carregadas."""

from collections.abc import Sequence
from copy import deepcopy
from dataclasses import replace

from ..domain.models import Category
from .context import ToolSchema


def with_catalog_categories(
    schemas: Sequence[ToolSchema], categories: Sequence[Category]
) -> tuple[ToolSchema, ...]:
    """O modelo recebe, e o servidor valida, os nomes que existem nos dados."""
    ordered = sorted(categories, key=lambda category: category.category_id)
    guide = "; ".join(f"{c.name}: {c.description}" if c.description else c.name for c in ordered)
    completed = []
    for schema in schemas:
        if schema.name == "search_products":
            input_schema = deepcopy(dict(schema.input_schema))
            category = input_schema["properties"]["category"]
            category["enum"] = [c.name for c in ordered]
            category["description"] = f"Categoria do catálogo. {guide}"
            schema = replace(schema, input_schema=input_schema)
        completed.append(schema)
    return tuple(completed)
