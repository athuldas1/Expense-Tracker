from django import template

register = template.Library()

CATEGORY_ICON_MAP = {
    'salary': 'bi-wallet2',
    'freelance': 'bi-briefcase',
    'business': 'bi-building',
    'gift': 'bi-gift',
    'bonus': 'bi-award',
    'investment': 'bi-graph-up-arrow',
    'rent': 'bi-house-door',
    'food': 'bi-basket',
    'grocery': 'bi-basket2',
    'groceries': 'bi-basket2',
    'travel': 'bi-airplane',
    'transport': 'bi-bus-front',
    'shopping': 'bi-bag',
    'hospital': 'bi-heart-pulse',
    'medicine': 'bi-capsule',
    'medical': 'bi-heart-pulse',
    'project': 'bi-briefcase',
    'education': 'bi-book',
    'entertainment': 'bi-film',
    'bills': 'bi-receipt',
    'utilities': 'bi-lightning-charge',
}

TYPE_DEFAULTS = {
    'income': 'bi-cash-stack',
    'expense': 'bi-credit-card-2-front',
}

@register.filter
def category_icon(value):
    if not value:
        return 'bi-tag'
    text = str(value).strip().lower()
    for key, icon in CATEGORY_ICON_MAP.items():
        if key in text:
            return icon
    return 'bi-tag'

@register.filter
def type_icon(value):
    return TYPE_DEFAULTS.get(str(value).strip().lower(), 'bi-tag')
