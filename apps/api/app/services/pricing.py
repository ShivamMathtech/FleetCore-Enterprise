from math import ceil
from app.models import VehicleCategory


def calculate_booking_price(category: VehicleCategory, start_at, end_at) -> dict[str, float]:
    seconds = max(1, (end_at - start_at).total_seconds())
    days = max(1, ceil(seconds / 86400))
    base_amount = round(category.base_daily_rate * days, 2)
    tax_amount = round(base_amount * 0.18, 2)
    deposit_amount = round(category.deposit_amount, 2)
    total_amount = round(base_amount + tax_amount, 2)
    return {
        "days": days,
        "base_amount": base_amount,
        "tax_amount": tax_amount,
        "deposit_amount": deposit_amount,
        "total_amount": total_amount,
    }
