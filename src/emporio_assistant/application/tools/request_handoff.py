"""Encaminhamento de demonstração: registra um ticket e não notifica ninguém."""

import itertools
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ...domain.store_hours import is_open, next_opening
from ..context import TurnContext
from ..ports import OrderRepository

COMPLAINT_DEADLINE = "até 24 horas úteis"  # manual §7.3


@dataclass(frozen=True)
class Ticket:
    ticket_ref: str
    reason: str
    summary: str
    order_id: int | None


class RequestHandoff:
    def __init__(self, orders: OrderRepository) -> None:
        self._orders = orders
        self.tickets: deque[Ticket] = deque(maxlen=200)  # memória limitada
        self._numbers = itertools.count(1)  # seguro entre requisições simultâneas

    def __call__(self, arguments: Mapping[str, Any], context: TurnContext) -> dict[str, Any]:
        owned = {order.order_id for order in self._orders.orders_for_customer(context.customer.customer_id)}
        order_id = arguments.get("order_id")
        ticket = Ticket(
            ticket_ref=f"DEMO-{next(self._numbers)}",
            reason=arguments["reason"],
            summary=arguments["summary"],
            order_id=order_id if order_id in owned else None,
        )
        self.tickets.append(ticket)
        opening = next_opening(context.now)
        return {
            "ticket_ref": ticket.ticket_ref,
            "reason": ticket.reason,
            "human_notified": False,
            # Só reclamação tem prazo no manual; não inventar para os demais motivos.
            "response_deadline": COMPLAINT_DEADLINE if ticket.reason == "complaint" else None,
            "store_open_now": is_open(context.now),
            "next_opening": None if opening is None else opening.isoformat(),
        }
