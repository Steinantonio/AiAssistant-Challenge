"""Direito de arrependimento (manual §4.1): compra online, 7 dias após o recebimento."""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum

from .models import Order, OrderStatus, PurchaseChannel

WINDOW_DAYS = 7


class WithdrawalStatus(StrEnum):
    WITHIN_WINDOW = "within_window"
    EXPIRED = "expired"
    NOT_DELIVERED = "not_delivered"
    NOT_ONLINE = "not_online"
    NOT_APPLICABLE = "not_applicable"


@dataclass(frozen=True)
class Withdrawal:
    """Indica o prazo; não aprova devolução (estado do produto não é verificável)."""

    status: WithdrawalStatus
    deadline: date | None = None
    days_since_delivery: int | None = None


def compute_withdrawal(order: Order, today: date) -> Withdrawal:
    if order.status is OrderStatus.CANCELLED:
        return Withdrawal(WithdrawalStatus.NOT_APPLICABLE)
    if order.purchase_channel is PurchaseChannel.STORE:
        return Withdrawal(WithdrawalStatus.NOT_ONLINE)
    if order.delivered_at is None or order.delivered_at > today:
        return Withdrawal(WithdrawalStatus.NOT_DELIVERED)
    deadline = order.delivered_at + timedelta(days=WINDOW_DAYS)
    status = WithdrawalStatus.WITHIN_WINDOW if today <= deadline else WithdrawalStatus.EXPIRED
    return Withdrawal(status, deadline, (today - order.delivered_at).days)
