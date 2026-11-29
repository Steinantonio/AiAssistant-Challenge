from datetime import date
from decimal import Decimal

import pytest

from emporio_assistant.domain.models import (
    Availability,
    Order,
    OrderItem,
    OrderStatus,
    Product,
    ProductStatus,
    PurchaseChannel,
)
from emporio_assistant.domain.pricing import (
    availability,
    discounted_price,
    installment_within_minimum,
    order_warnings,
    pix_price,
)
from emporio_assistant.domain.store_hours import is_open, next_opening
from emporio_assistant.domain.text import search_tokens
from emporio_assistant.domain.withdrawal import WithdrawalStatus, compute_withdrawal
from tests.fakes import moment


def product(status=ProductStatus.ACTIVE, stock=1, price="100"):
    return Product(1, "Violão", 5, Decimal(price), stock, status, None)


def order(**changes):
    values = dict(
        order_id=21,
        customer_id=2,
        order_date=date(2026, 3, 16),
        status=OrderStatus.DELIVERED,
        total_brl=Decimal("100"),
        payment_method="debit",
        tracking_code=None,
        estimated_delivery=date(2026, 3, 20),
        purchase_channel=PurchaseChannel.ONLINE,
        delivered_at=date(2026, 3, 20),
        items=(OrderItem(1, 1),),
    )
    return Order(**{**values, **changes})


@pytest.mark.parametrize(
    ("status", "stock", "expected"),
    [
        (ProductStatus.ACTIVE, 3, Availability.AVAILABLE),
        (ProductStatus.ACTIVE, 0, Availability.OUT_OF_STOCK),
        (ProductStatus.DISCONTINUED, 13, Availability.DISCONTINUED),
        (ProductStatus.COMING_SOON, 2, Availability.COMING_SOON),
    ],
)
def test_availability_and_active_promotions(status, stock, expected):
    assert availability(product(status, stock)) is expected


@pytest.mark.parametrize(
    ("price", "percent", "final"),
    [("2399", "18", "1967.18"), ("5999", "8", "5519.08"), ("549", "20", "439.20"), ("359", "10", "323.10")],
)
def test_promotional_prices_match_evaluation_cases(price, percent, final):
    assert discounted_price(Decimal(price), Decimal(percent)) == Decimal(final)


def test_product_price_and_pix_price():
    assert pix_price(Decimal("2199")) == Decimal("2089.05")


@pytest.mark.parametrize(
    ("total", "installments", "valid"),
    [("349.90", 3, True), ("349.90", 6, False), ("450", 5, True), ("459.90", 12, False)],
)
def test_installment_minimum_follows_section_3_1(total, installments, valid):
    assert installment_within_minimum(Decimal(total), installments) is valid


def test_order_warnings_flag_inconsistent_total_and_unreleased_item():
    assert order_warnings(order(), {1: product()}) == ()
    assert order_warnings(order(total_brl=Decimal("90")), {1: product()}) == ("total_differs_from_items",)
    assert order_warnings(order(payment_method="pix", total_brl=Decimal("95")), {1: product()}) == ()
    assert order_warnings(order(), {1: product(ProductStatus.COMING_SOON)}) == ("item_not_on_sale",)


@pytest.mark.parametrize(
    ("changes", "today", "expected"),
    [
        ({}, date(2026, 3, 25), WithdrawalStatus.WITHIN_WINDOW),
        ({}, date(2026, 3, 27), WithdrawalStatus.WITHIN_WINDOW),
        ({}, date(2026, 3, 28), WithdrawalStatus.EXPIRED),
        ({}, date(2026, 3, 19), WithdrawalStatus.NOT_DELIVERED),
        ({"purchase_channel": PurchaseChannel.STORE}, date(2026, 3, 25), WithdrawalStatus.NOT_ONLINE),
        ({"status": OrderStatus.CANCELLED}, date(2026, 3, 25), WithdrawalStatus.NOT_APPLICABLE),
        ({"delivered_at": None}, date(2026, 3, 25), WithdrawalStatus.NOT_DELIVERED),
    ],
)
def test_withdrawal_window_rules(changes, today, expected):
    result = compute_withdrawal(order(**changes), today)
    assert result.status is expected
    if expected is WithdrawalStatus.WITHIN_WINDOW:
        assert result.deadline == date(2026, 3, 27)


@pytest.mark.parametrize(
    ("now", "opens"),
    [
        ("2026-03-29T10:00:00", "2026-03-30T09:00:00"),  # domingo
        ("2026-03-28T13:00:00", "2026-03-30T09:00:00"),  # sábado após o fechamento
        ("2026-03-25T08:00:00", "2026-03-25T09:00:00"),
        ("2026-03-25T18:00:00", "2026-03-26T09:00:00"),
        ("2026-03-25T10:00:00", None),
    ],
)
def test_store_hours_and_next_opening(now, opens):
    assert next_opening(moment(now)) == (moment(opens) if opens else None)
    assert is_open(moment(now)) is (opens is None)


def test_search_tokens_ignore_accent_case_and_plural():
    assert search_tokens("VIOLÕES, Saxofones e Bass") == ["violao", "saxofone", "e", "bass"]
