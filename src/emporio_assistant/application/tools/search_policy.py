"""Trechos do manual, com referência de seção e página."""

from collections.abc import Mapping
from typing import Any

from ..context import TurnContext
from ..ports import PolicyIndex


class SearchPolicy:
    def __init__(self, index: PolicyIndex) -> None:
        self._index = index

    def __call__(self, arguments: Mapping[str, Any], context: TurnContext) -> dict[str, Any]:
        result = self._index.search(arguments["query"], arguments.get("max_results", 3))
        return {
            "passages": [
                {
                    "section_id": passage.section_id,
                    "title": passage.title,
                    "page": passage.page,
                    "text": passage.text,
                    "source_version": passage.source_version,
                    "source_ref": f"policy:{passage.section_id}:p{passage.page}",
                }
                for passage in result.passages
            ],
            "conflicts": [
                {
                    "conflict_id": conflict.conflict_id,
                    "section_ids": list(conflict.section_ids),
                    "note": conflict.note,
                }
                for conflict in result.conflicts
            ],
        }
