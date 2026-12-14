"""Delivery, payment and protection options shared by the shop pages."""

DELIVERY_METHODS = {
    'branch': 'Відділення Нової пошти',
    'courier': 'Кур’єр Нової пошти',
    'pickup': 'Самовивіз у Луцьку',
}
PAYMENT_METHODS = {
    'receipt': 'Оплата при отриманні',
    'pickup': 'Оплата в магазині',
    'installments': 'Оплата частинами',
}
INSTALLMENT_COUNTS = (3, 6, 12, 24)
DEFAULT_INSTALLMENT_COUNT = INSTALLMENT_COUNTS[-1]
PICKUP_ADDRESS = 'Луцьк, ТРЦ Port City, проспект Соборності, 43, 2 поверх'
MAX_RENTAL_DAYS = 30
RENTAL_STATUSES = {
    'pending': 'На розгляді',
    'confirmed': 'Підтверджено',
    'declined': 'Відхилено',
    'cancelled': 'Скасовано',
}
RENTAL_MODEL_RATES = {
    'Ноутбук': {
        'asus rog strix g18': 1000,
        'asus rog zephyrus g16': 1100,
        'asus rog strix g16': 800,
        'ноутбук dell alienware 16': 950,
        'hp elitebook 6': 500,
    },
    'Приставка': {
        'sony playstation 5': 700,
        'sony playstation 4': 390,
        'microsoft xbox series x': 650,
        'microsoft xbox series s': 600,
    },
}
# Estimated daily rates in UAH for comparable models, in descending retail price bands.
RENTAL_PRICE_BANDS = {
    'Ноутбук': ((180_000, 1050), (110_000, 850), (50_000, 400), (0, 350)),
    'Стаціонарний ПК': ((150_000, 950), (100_000, 800), (55_000, 650), (0, 500)),
    'Приставка': ((45_000, 700), (30_000, 600), (0, 500)),
}

PROTECTION_PLANS = (
    ('breakdown', 'Захист від поломок', 3199, 6149),
    ('screen', 'Захист екрана', 8849, 11349),
    ('replacement', 'Експрес-заміна', 13199, 17249),
)


def protection_plans(category):
    if category not in RENTAL_PRICE_BANDS:
        return ()
    return tuple(plan for plan in PROTECTION_PLANS if plan[0] != 'screen' or category == 'Ноутбук')


def installment_count(value):
    return next((count for count in INSTALLMENT_COUNTS if value == str(count)), None)


def rental_daily_rate(product):
    """Return the daily rate, or None for products outside the rental catalog."""
    category = product['category']
    name = product['name'].casefold()
    for prefix, rate in RENTAL_MODEL_RATES.get(category, {}).items():
        if name.startswith(prefix):
            return rate
    return next((rate for minimum, rate in RENTAL_PRICE_BANDS.get(category, ()) if product['price'] >= minimum), None)
