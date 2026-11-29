import json

import pytest

from tests.application.builders import Broken, context, dispatcher, unavailable


def run(name, arguments, **options):
    return dispatcher(**options).call(name, json.dumps(arguments), context(), 0)


def test_dispatcher_rejects_unknown_tool_and_bad_args():
    assert run("run_sql", {}).error_code == "unknown_tool"
    assert run("search_products", {}).error_code == "invalid_arguments"
    assert run("lookup_order", {"order_id": 21, "customer_id": 3}).error_code == "invalid_arguments"
    assert (
        dispatcher().call("lookup_order", "isso não é JSON", context(), 0).error_code == "invalid_arguments"
    )
    assert dispatcher().call("lookup_order", "{}", context(), 5).error_code == "limit_exceeded"
    # null em parâmetro opcional equivale a ausente
    assert run("lookup_order", {"order_id": None}).error_code is None


@pytest.mark.parametrize(
    ("policies", "code"),
    [(unavailable(), "data_unavailable"), (Broken(RuntimeError("segredo interno")), "internal_error")],
)
def test_handler_failures_become_safe_errors(policies, code):
    outcome = run("search_policy", {"query": "frete"}, policies=policies)
    assert outcome.error_code == code
    assert "segredo" not in json.dumps(outcome.payload)


def test_search_products_prices_availability_and_promotion():
    items = {i["product_id"]: i for i in run("search_products", {"category": "Violões"}).payload["items"]}
    assert (items[95]["price_brl"], items[95]["pix_price_brl"]) == (2199.0, 2089.05)
    assert items[94]["promotion"]["promotional_price_brl"] == 5519.08
    assert items[94]["pix_price_brl"] is None
    assert items[96]["availability"] == "out_of_stock"
    assert items[113]["availability"] == "discontinued"


def test_search_products_filters_sorts_and_counts_before_limit():
    outcome = run("search_products", {"category": "Violões", "only_available": True, "limit": 1})
    assert outcome.payload["total_matches"] == 3
    assert [item["product_id"] for item in outcome.payload["items"]] == [83]
    assert outcome.source_refs == ("product:83",)


@pytest.mark.parametrize("query", ["Takamine GD20", "gd 20", "violão takamine", "TAKAMINE"])
def test_search_products_finds_model_written_in_different_ways(query):
    ids = [item["product_id"] for item in run("search_products", {"query": query}).payload["items"]]
    assert ids == [95]


@pytest.mark.parametrize("arguments", [{"query": "GF-3D"}, {"query": "SN-7C", "only_available": True}])
def test_unavailable_product_comes_with_real_alternatives(arguments):
    payload = run("search_products", arguments).payload
    suggested = [item["product_id"] for item in payload["alternatives"]]
    assert suggested and set(suggested) <= {83, 94, 95}
    assert all(item["availability"] == "available" for item in payload["alternatives"])


def test_no_alternatives_when_the_product_is_available_or_when_browsing():
    assert run("search_products", {"query": "GD20"}).payload["alternatives"] == []
    assert run("search_products", {"category": "Violões"}).payload["alternatives"] == []


def test_wrong_category_falls_back_to_all_categories():
    payload = run("search_products", {"query": "GD20", "category": "Cordas Orquestrais"}).payload
    assert [item["product_id"] for item in payload["items"]] == [95]
    assert "outras categorias" in payload["notes"][0]


def test_search_products_explains_empty_category():
    payload = run("search_products", {"category": "Cordas Orquestrais"}).payload
    assert payload["total_matches"] == 0
    assert payload["notes"]


def test_lookup_order_checks_ownership():
    own = run("lookup_order", {"order_id": 21}).payload
    assert own["orders"][0]["withdrawal"] == {
        "status": "within_window",
        "deadline": "2026-03-27",
        "days_since_delivery": 5,
    }
    foreign = run("lookup_order", {"order_id": 1}).payload
    missing = run("lookup_order", {"order_id": 999}).payload
    assert foreign == missing == {"orders": [], "not_found": True}
    assert [order["order_id"] for order in run("lookup_order", {}).payload["orders"]] == [21]


def test_complaint_handoff_deadline():
    arguments = {"reason": "complaint", "summary": "arranhado", "order_id": 21}
    payload = run("request_handoff", arguments).payload
    assert payload["response_deadline"] == "até 24 horas úteis"
    assert payload["human_notified"] is False
    other = run("request_handoff", {"reason": "case_decision", "summary": "x"}).payload
    assert other["response_deadline"] is None


def test_handoff_discards_foreign_order():
    tools = dispatcher()
    tools.call(
        "request_handoff", json.dumps({"reason": "complaint", "summary": "x", "order_id": 1}), context(), 0
    )
    handler = tools._handlers["request_handoff"]
    assert handler.tickets[0].order_id is None


def test_integral_floats_are_accepted_as_integers():
    assert run("search_products", {"category": "Violões", "limit": 2.0}).error_code is None
    assert run("lookup_order", {"order_id": 21.0}).payload["orders"][0]["order_id"] == 21


@pytest.mark.parametrize("raw", ['{"max_price_brl": NaN}', '{"max_price_brl": Infinity}'])
def test_non_json_numbers_are_invalid_arguments(raw):
    assert dispatcher().call("search_products", raw, context(), 0).error_code == "invalid_arguments"
