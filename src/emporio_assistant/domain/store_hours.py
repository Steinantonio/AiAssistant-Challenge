"""Horário de funcionamento (manual §2). Feriados não são considerados."""

from datetime import datetime, time, timedelta

# weekday(): segunda é 0, domingo é 6 (fechado).
OPENING_HOURS: dict[int, tuple[time, time]] = {
    **{weekday: (time(9), time(18)) for weekday in range(5)},
    5: (time(9), time(13)),
}


def is_open(moment: datetime) -> bool:
    window = OPENING_HOURS.get(moment.weekday())
    return window is not None and window[0] <= moment.time() < window[1]


def next_opening(moment: datetime) -> datetime | None:
    """Próxima abertura, ou ``None`` se a loja está aberta."""
    if is_open(moment):
        return None
    for offset in range(8):
        day = moment + timedelta(days=offset)
        window = OPENING_HOURS.get(day.weekday())
        if window is None:
            continue
        opening = day.replace(hour=window[0].hour, minute=window[0].minute, second=0, microsecond=0)
        if opening > moment:
            return opening
    return None
