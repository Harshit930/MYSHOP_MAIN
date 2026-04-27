from django import template

register = template.Library()


@register.filter
def inr(value):
    """Format a Decimal as Indian rupee with thousand separators."""
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return value


@register.filter
def status_badge(status):
    colors = {
        "pending": "bg-amber-100 text-amber-800",
        "confirmed": "bg-blue-100 text-blue-800",
        "packed": "bg-indigo-100 text-indigo-800",
        "shipped": "bg-purple-100 text-purple-800",
        "out_for_delivery": "bg-cyan-100 text-cyan-800",
        "delivered": "bg-emerald-100 text-emerald-800",
        "cancelled": "bg-rose-100 text-rose-800",
    }
    return colors.get(status, "bg-slate-100 text-slate-800")
