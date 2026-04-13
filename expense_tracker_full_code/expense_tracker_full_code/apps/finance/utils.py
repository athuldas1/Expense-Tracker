from datetime import date, timedelta
from django.db.models import Sum

def sum_amount(qs, field="amount"):
    return float(qs.aggregate(s=Sum(field))["s"] or 0)

def range_daily(d: date):
    return d, d

def range_weekly(d: date):
    start = d - timedelta(days=d.weekday())
    end = start + timedelta(days=6)
    return start, end

def range_monthly(d: date):
    start = d.replace(day=1)
    if start.month == 12:
        next_month = start.replace(year=start.year + 1, month=1, day=1)
    else:
        next_month = start.replace(month=start.month + 1, day=1)
    end = next_month - timedelta(days=1)
    return start, end


def spending_warning(total_income: float, total_expense: float, *, near_pct: float = 90.0, warn_pct: float = 80.0):
    """Return a human-friendly warning string when spending is high.

    - Exceed income -> highest priority
    - Near income (>= near_pct and < 100%) -> "close" alert
    - High spend (>= warn_pct) -> standard warning
    """
    if total_income <= 0:
        return None

    spend_pct = (total_expense / total_income) * 100.0

    if total_expense > total_income:
        return "⚠ Expenses exceed income!"
    if spend_pct >= near_pct:
        return f"⚠ Expenses are very close to your income ({spend_pct:.0f}%). Try to reduce spending."
    if spend_pct >= warn_pct:
        return f"⚠ You have spent over {warn_pct:.0f}% of your income."
    return None
