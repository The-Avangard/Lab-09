"""Каталог, кошик і оформлення замовлення AVANGARD SHOP."""

import json
import math
import re
from collections import Counter
from datetime import date

from flask import Blueprint, abort, flash, g, jsonify, make_response, redirect, render_template, request, session, url_for

import models
from shop_options import (
    DEFAULT_INSTALLMENT_COUNT, DELIVERY_METHODS, INSTALLMENT_COUNTS, MAX_RENTAL_DAYS,
    PAYMENT_METHODS, PICKUP_ADDRESS, PROTECTION_PLANS, installment_count, protection_plans, rental_daily_rate,
)
from .auth import EMAIL_RE, require_form_csrf


shop_bp = Blueprint('shop', __name__)
MAX_QUANTITY = 99
QUICK_SPEC_TYPES = (
    ('processor', 'Процесор', r'\b(?:процесор|cpu|ryzen|core|celeron|pentium)\b'),
    ('memory', 'Оперативна пам’ять', r'\b(?:озп|ram|ddr[3-5]|lpddr[3-5](?:x)?)\b|^пам[’\x27]ять\s*:|^оперативна пам'),
    ('storage', 'Вбудоване сховище', r'\b(?:ssd|hdd|nvme|накопичувач|сховище)\b'),
    ('graphics', 'Відеокарта', r'\b(?:відеокарта|графіка|gpu|geforce|radeon|rtx|gtx|graphics)\b|\bintel arc\b'),
)


def get_quick_specs(specifications):
    details = []
    for key, label, pattern in QUICK_SPEC_TYPES:
        value = next((item for item in specifications if re.search(pattern, item, re.IGNORECASE)), None)
        if value is not None:
            details.append((key, label, value))
    return details


# Ordered alternatives for each use case. Never substitute an unrelated product.
LAPTOP_CHOICES = {
    'study': ('Acer Aspire Lite', 'HP OmniBook 3', 'Asus Vivobook 14'),
    'work': ('Asus Zenbook 14', 'HP EliteBook 6', 'Asus Vivobook 14 Flip'),
    'game': ('Asus ROG Strix G16', 'Asus ROG Zephyrus G16', 'Asus ROG Strix G18'),
}


def laptop_recommendations(products):
    """Use the same available inventory and specifications as the catalogue."""
    laptops = [item for item in products if item['category'] == 'Ноутбук' and item['is_available']]
    recommendations = {}
    used = set()
    for purpose, choices in LAPTOP_CHOICES.items():
        match = next((
            (title, item) for title in choices for item in laptops
            if item['id'] not in used and item['name'].casefold().startswith(title.casefold())
        ), None)
        if not match:
            continue
        title, product = match
        used.add(product['id'])
        brand, series = title.split(' ', 1)
        parts = split_specifications(product['specifications'])
        specs = {key: value for key, _, value in get_quick_specs(parts)}
        specs['screen'] = next((p.partition(':')[2].strip() for p in parts if p.startswith('Екран:')), '')
        recommendations[purpose] = {
            'product': product, 'brand': 'ASUS' if brand == 'Asus' else brand,
            'series': series, 'specs': specs,
        }
    return recommendations


def split_specifications(text):
    return [part.strip() for part in text.replace(' · ', '\n').splitlines() if part.strip()]


def get_cart():
    """Повертає кошик у форматі {id_товару: кількість}."""
    cart = {}

    for product_id, quantity in session.get('cart', {}).items():
        try:
            product_id = int(product_id)
            quantity = int(quantity)
        except (TypeError, ValueError):
            continue

        if product_id > 0 and quantity > 0:
            cart[product_id] = min(quantity, MAX_QUANTITY)

    return cart


def save_cart(cart):
    """Зберігає у сесії id товарів і кількість, без цін."""
    session['cart'] = {
        str(product_id): quantity
        for product_id, quantity in cart.items()
    }
    if not cart:
        session.pop('cart_installments', None)


def build_cart_lines():
    """Формує рядки кошика з актуальними товарами з бази."""
    cart = get_cart()
    products = models.get_products_by_ids(cart.keys())
    lines = []

    for product in products:
        if product['is_available']:
            quantity = cart[product['id']]
            lines.append({
                'product': product,
                'quantity': quantity,
                'subtotal': round(product['price'] * quantity, 2),
            })

    # Прибираємо товари, які вже недоступні або відсутні в базі.
    if len(lines) != len(cart):
        save_cart({
            line['product']['id']: line['quantity']
            for line in lines
        })

    return lines


def cart_preview(product=None, message='', status=200):
    lines = build_cart_lines()
    cart_ids = {line['product']['id'] for line in lines}
    if product:
        lines.sort(key=lambda line: line['product']['id'] != product['id'])
    category = product['category'] if product else (lines[0]['product']['category'] if lines else '')
    recommendations = [item for item in models.get_products() if item['id'] not in cart_ids]
    recommendations.sort(key=lambda item: item['category'] != category)
    response = jsonify(
        html=render_template(
            'cart_preview.html',
            lines=lines,
            total=round(sum(line['subtotal'] for line in lines), 2),
            recommendations=recommendations[:8],
        ),
        cart_count=sum(line['quantity'] for line in lines),
        message=message,
    )
    response.cache_control.no_store = True
    return response, status


def catalog_price_arg(name):
    price = request.args.get(name, type=float)
    if price is None or not math.isfinite(price) or price < 0:
        return None
    return int(price) if price.is_integer() else price


@shop_bp.route('/catalog')
def catalog():
    """Пошук за текстом, кількома категоріями та діапазоном ціни."""
    query = request.args.get('q', '').strip()
    search_term = query.casefold()
    categories = {
        category.strip() for category in request.args.getlist('category')
    }.intersection(models.PRODUCT_CATEGORIES)

    min_price = catalog_price_arg('min_price')
    max_price = catalog_price_arg('max_price')
    if min_price is not None and max_price is not None and min_price > max_price:
        min_price, max_price = max_price, min_price

    inventory = models.get_products()
    matches = [
        product for product in inventory
        if any(search_term in product[field].casefold() for field in ('name', 'description', 'specifications'))
    ]
    within_price = [
        product for product in matches
        if (min_price is None or product['price'] >= min_price)
        and (max_price is None or product['price'] <= max_price)
    ]

    category_counts = Counter(product['category'] for product in within_price)
    price_scope = [product['price'] for product in matches if not categories or product['category'] in categories]
    if not price_scope:
        price_scope = [product['price'] for product in matches or inventory]

    return render_template(
        'catalog.html',
        products=[product for product in within_price if not categories or product['category'] in categories],
        category_groups=models.CATALOG_CATEGORY_GROUPS,
        category_counts=category_counts,
        search_query=query,
        selected_categories=categories,
        min_price=min_price,
        max_price=max_price,
        price_floor=math.floor(min(price_scope, default=0)),
        price_ceiling=math.ceil(max(price_scope, default=0)),
    )


@shop_bp.get('/rentals')
def rentals():
    filters = {key: request.args[key] for key in ('q', 'category') if request.args.get(key)}
    return redirect(url_for('shop.catalog', **filters))


@shop_bp.route('/catalog/<int(min=1,max=9223372036854775807):product_id>')
def product_detail(product_id):
    """Показує фото, ціну, опис і характеристики одного товару."""
    product = models.get_product(product_id)
    if product is None:
        abort(404)

    previous = [pid for pid in session.get('viewed', []) if pid != product_id][:4]
    session['viewed'] = [product_id, *previous]
    alternatives = models.get_alternatives(product)
    shown = {item['id'] for item in alternatives}
    recent = {item['id']: item for item in models.get_products_by_ids(previous)
              if item['is_available'] and item['id'] not in shown}
    specifications = split_specifications(product['specifications'])
    showcase = models.get_product_showcase(product_id)
    photos = [product['image_url']] if product['image_url'] else []
    if showcase:
        photos.extend(url for url in json.loads(showcase['image_urls']) if url not in photos)
    return render_template(
        'product_detail.html',
        product=product,
        specifications=specifications,
        alternatives=alternatives,
        recent=[recent[pid] for pid in previous if pid in recent],
        quick_specs=get_quick_specs(specifications),
        photos=photos,
        showcase=showcase,
        protection_plans=protection_plans(product['category']),
        installment_counts=INSTALLMENT_COUNTS,
        default_installment_count=DEFAULT_INSTALLMENT_COUNT,
        rental_rate=rental_daily_rate(product),
    )


@shop_bp.route('/rentals/<int(min=1,max=9223372036854775807):product_id>', methods=['GET', 'POST'])
def rent_product(product_id):
    product = models.get_product(product_id)
    daily_rate = rental_daily_rate(product) if product and product['is_available'] else None
    if daily_rate is None:
        abort(404)

    values = {
        'customer_name': g.account['name'] if g.account else '',
        'phone': g.account['phone'] if g.account else '',
        'pickup_date': '', 'return_date': '',
    }
    today = date.today()
    errors = {}
    if request.method == 'POST':
        require_form_csrf()
        values = {key: request.form.get(key, '').strip() for key in values}
        if not 2 <= len(values['customer_name']) <= 100:
            errors['customer_name'] = 'Вкажіть ім’я та прізвище.'
        try:
            phone = models.normalize_order_phone(values['phone'])
        except ValueError as error:
            errors['phone'] = str(error)

        dates = {}
        for key in ('pickup_date', 'return_date'):
            try:
                parsed = date.fromisoformat(values[key])
                if values[key] != parsed.isoformat():
                    raise ValueError
                dates[key] = parsed
            except ValueError:
                errors[key] = 'Вкажіть дату.'
        if 'pickup_date' in dates and dates['pickup_date'] < today:
            errors['pickup_date'] = 'Оберіть сьогоднішню дату або пізнішу.'
        if len(dates) == 2 and not 1 <= (dates['return_date'] - dates['pickup_date']).days <= MAX_RENTAL_DAYS:
            errors['return_date'] = f'Виберіть строк оренди від 1 до {MAX_RENTAL_DAYS} діб.'
        if not errors:
            try:
                rental_id = models.create_rental_request(
                    product_id, values['customer_name'], phone, dates['pickup_date'], dates['return_date'],
                    g.account['id'] if g.account else None,
                )
            except ValueError as error:
                errors['request'] = str(error)
            else:
                flash(f'Заявку на оренду №{rental_id} прийнято. Очікуйте підтвердження за телефоном.', 'success')
                destination = url_for('auth.account_rentals') if g.account else url_for('shop.rent_product', product_id=product_id)
                return redirect(destination, code=303)

    response = make_response(render_template(
        'rental_form.html', product=product, values=values, errors=errors, today=today.isoformat(),
        max_days=MAX_RENTAL_DAYS, daily_rate=daily_rate,
        pickup_address=PICKUP_ADDRESS,
    ), 400 if errors else 200)
    response.cache_control.no_store = True
    return response


@shop_bp.route('/cart/add/<int(min=1,max=9223372036854775807):product_id>', methods=['POST'])
def add_to_cart(product_id):
    is_installment_request = 'installments_count' in request.form
    show_preview = request.headers.get('X-Cart-Preview') == '1' and not is_installment_request
    require_form_csrf()

    product = models.get_product(product_id)
    redirect_url = url_for('shop.catalog')
    if product is not None and request.form.get('return_to') == 'product':
        redirect_url = url_for('shop.product_detail', product_id=product_id)

    if product is None or not product['is_available']:
        if show_preview:
            return cart_preview(message='Цей товар зараз недоступний.', status=409)
        flash('Цей товар зараз недоступний.', 'error')
        return redirect(redirect_url)

    cart = get_cart()
    if is_installment_request:
        count = installment_count(request.form['installments_count'])
        if count is None:
            abort(400, description='Оберіть доступну кількість платежів.')
        session['cart_installments'] = count
        cart.setdefault(product_id, 1)
        save_cart(cart)
        return redirect(url_for('shop.cart'), code=303)

    quantity = cart.get(product_id, 0)
    if show_preview and quantity == MAX_QUANTITY:
        return cart_preview(product, f'У кошику вже максимальна кількість цього товару — {MAX_QUANTITY}.', 409)
    cart[product_id] = min(quantity + 1, MAX_QUANTITY)
    save_cart(cart)

    if show_preview:
        return cart_preview(product, f'«{product["name"]}» додано до кошика.')

    flash(f'«{product["name"]}» додано до кошика.', 'success')
    return redirect(redirect_url)


@shop_bp.post('/catalog/<int(min=1,max=9223372036854775807):product_id>/clear-history')
def clear_history(product_id):
    require_form_csrf()
    session.pop('viewed', None)
    return redirect(url_for('shop.product_detail', product_id=product_id), code=303)


@shop_bp.post('/account/orders/<int(min=1,max=9223372036854775807):order_id>/repeat')
def repeat_order(order_id):
    if g.account is None:
        return redirect(url_for('auth.login'), code=303)
    require_form_csrf()
    receipt = models.get_order_receipt(order_id, g.account['id'])
    if receipt is None:
        abort(404)

    cart = get_cart()
    available = {p['id'] for p in models.get_products_by_ids(
        item['product_id'] for item in receipt['items']
    ) if p['is_available']}
    added = skipped = 0
    for item in receipt['items']:
        pid = item['product_id']
        current = cart.get(pid, 0)
        count = min(item['quantity'], MAX_QUANTITY - current) if pid in available else 0
        if count:
            cart[pid] = current + count
        added += count
        skipped += item['quantity'] - count
    save_cart(cart)
    if added:
        flash(f'Додано до кошика за поточними цінами: {added} шт. Перевірте послуги та промокод.', 'success')
    if skipped:
        flash(f'Пропущено {skipped} шт. через недоступність або ліміт кількості.', 'error')
    return redirect(url_for('shop.cart'), code=303)


@shop_bp.route('/cart')
def cart():
    count = session.get('cart_installments')
    form_data = dict(
        customer_name='', email='', phone='', address='', promo_code='',
        payment_method='installments' if count else 'on_receipt',
        installments_count=str(count or DEFAULT_INSTALLMENT_COUNT),
    )
    if g.account is not None:
        form_data.update(
            customer_name=g.account['name'], email=g.account['email'], phone=g.account['phone'],
            delivery_method=g.account['delivery_method'], city=g.account['delivery_city'],
            address=g.account['delivery_address'],
        )
    return render_cart(form_data)


def render_cart(form_data, errors=None, status=200, selected_protection=None):
    lines = build_cart_lines()
    total = round(sum(line['subtotal'] for line in lines), 2)
    selected_protection = selected_protection or {}
    protection_total = sum(
        prices[years - 1] * line['quantity']
        for line in lines
        for key, _, *prices in protection_plans(line['product']['category'])
        if (years := selected_protection.get(line['product']['id'], {}).get(key))
    )

    response = make_response(render_template(
        'cart.html',
        lines=lines,
        total=total,
        protection_total=protection_total,
        max_quantity=MAX_QUANTITY,
        delivery_methods=DELIVERY_METHODS,
        payment_methods=PAYMENT_METHODS,
        installment_counts=INSTALLMENT_COUNTS,
        default_installment_count=str(DEFAULT_INSTALLMENT_COUNT),
        pickup_address=PICKUP_ADDRESS,
        protection_plans=protection_plans,
        selected_protection=selected_protection,
        form_data=form_data,
        errors=errors or {},
    ), status)
    response.cache_control.no_store = True
    return response


@shop_bp.route('/cart/update/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    require_form_csrf()
    cart = get_cart()

    if product_id in cart:
        try:
            quantity = int(request.form.get('quantity', '1'))
        except ValueError:
            quantity = 1

        if quantity <= 0:
            cart.pop(product_id)
        else:
            cart[product_id] = min(quantity, MAX_QUANTITY)

        save_cart(cart)

    return redirect(url_for('shop.cart'))


@shop_bp.route('/cart/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    show_preview = request.headers.get('X-Cart-Preview') == '1'
    require_form_csrf()
    cart = get_cart()
    cart.pop(product_id, None)
    save_cart(cart)

    if show_preview:
        return cart_preview(message='Товар прибрано з кошика.')
    return redirect(url_for('shop.cart'))


@shop_bp.post('/cart/promo')
def preview_promo():
    """Quote against current prices without changing the cart or creating an order."""
    require_form_csrf()
    code = request.form.get('promo_code', '').strip()
    cart = get_cart()
    if not cart or not 1 <= len(code) <= 50:
        return jsonify(error='Перевірте кошик і введіть промокод.'), 400
    products = models.get_products_by_ids(cart)
    if len(products) != len(cart) or not all(p['is_available'] for p in products):
        return jsonify(error='Склад кошика змінився. Оновіть сторінку.'), 409
    amount = 0
    for product in products:
        pid = product['id']
        qty = request.form.get(f'quantity_{pid}', str(cart[pid]))
        if not re.fullmatch(r'[1-9][0-9]?', qty):
            return jsonify(error='Вкажіть кількість від 1 до 99.'), 400
        amount += product['price'] * int(qty)
    subtotal = round(amount, 2)
    try:
        discount = models.promo_discount(code, subtotal)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    return jsonify(subtotal=round(subtotal * 100), discount=round(discount * 100))


@shop_bp.route('/checkout', methods=['POST'])
def checkout():
    require_form_csrf()
    form_data = {
        field: request.form.get(field, '').strip()
        for field in (
            'customer_name', 'phone', 'email', 'address', 'promo_code',
            'city', 'delivery_method', 'recipient_name', 'recipient_phone',
            'payment_method', 'installments_count',
        )
    }
    payment = form_data['payment_method'] or 'on_receipt'
    count = installment_count(form_data['installments_count']) if payment == 'installments' else None
    cart = get_cart()
    edit_action = request.form.get('cart_action', '')
    selected_protection = {}
    for product_id in list(cart):
        if edit_action == f'remove:{product_id}':
            cart.pop(product_id)
            continue
        selected_protection[product_id] = {
            key: int(years)
            for key, *_ in PROTECTION_PLANS
            if (years := request.form.get(f'protection_{product_id}_{key}')) in ('1', '2')
        }
        quantity = request.form.get(f'quantity_{product_id}', str(cart[product_id]))
        if not quantity.isascii() or not quantity.isdecimal() or len(quantity) > 2:
            return render_cart(form_data, {'cart': 'Вкажіть кількість від 1 до 99.'}, 400, selected_protection)
        cart[product_id] = min(MAX_QUANTITY, max(1, int(quantity)))

    if edit_action:
        if count:
            session['cart_installments'] = count
        elif payment == 'on_receipt':
            session.pop('cart_installments', None)
        save_cart(cart)
        return render_cart(form_data, selected_protection=selected_protection)

    errors = {}
    if not 2 <= len(form_data['customer_name']) <= 100:
        errors['customer_name'] = 'Вкажіть ім’я покупця довжиною від 2 до 100 символів.'
    try:
        models.normalize_order_phone(form_data['phone'])
    except ValueError as error:
        errors['phone'] = str(error)
    email = form_data['email']
    if email and (len(email) > 254 or not EMAIL_RE.fullmatch(email)):
        errors['email'] = 'Вкажіть коректну електронну адресу.'
    method = form_data['delivery_method']
    city = form_data['city']
    address = form_data['address']
    checkout_details = {}
    if method and method not in DELIVERY_METHODS:
        errors['delivery_method'] = 'Оберіть спосіб доставки.'
    elif method == 'pickup':
        address = PICKUP_ADDRESS
        checkout_details = {'delivery': DELIVERY_METHODS[method], 'payment': PAYMENT_METHODS['pickup']}
    else:
        if method:
            if not 2 <= len(city) <= 100:
                errors['city'] = 'Вкажіть місто довжиною від 2 до 100 символів.'
            checkout_details = {'delivery': DELIVERY_METHODS[method], 'payment': PAYMENT_METHODS['receipt']}
        address_limit = 390 if method else 500
        if not 1 <= len(address) <= address_limit:
            errors['address'] = f'Вкажіть відділення або адресу доставки довжиною до {address_limit} символів.'
        if method:
            address = f'{city}, {address}'

    recipient_name = form_data['recipient_name']
    recipient_phone = form_data['recipient_phone']
    if recipient_name or recipient_phone:
        if not 2 <= len(recipient_name) <= 100:
            errors['recipient_name'] = 'Вкажіть ім’я та прізвище одержувача.'
        try:
            recipient_phone = models.normalize_order_phone(recipient_phone)
        except ValueError as error:
            errors['recipient_phone'] = str(error)
        checkout_details.update(recipient_name=recipient_name, recipient_phone=recipient_phone)
    if len(form_data['promo_code']) > 50:
        errors['promo_code'] = 'Промокод має містити не більше 50 символів.'
    if payment not in ('on_receipt', 'installments'):
        errors['payment_method'] = 'Оберіть доступний спосіб оплати.'
    elif payment == 'installments' and count is None:
        errors['installments_count'] = 'Оберіть доступну кількість платежів.'
    if errors:
        save_cart(cart)
        return render_cart(form_data, errors, 400, selected_protection)

    try:
        order_id = models.create_order(
            customer_name=form_data['customer_name'],
            phone=form_data['phone'],
            email=email,
            address=address,
            promo_code=form_data['promo_code'],
            cart=cart,
            checkout_details=checkout_details,
            selected_protection=selected_protection,
            account_id=g.account['id'] if g.account is not None else None,
            installments=count,
        )
    except ValueError as error:
        flash(str(error), 'error')
        save_cart(cart)
        return render_cart(form_data, status=400, selected_protection=selected_protection)

    save_cart({})
    session['checkout_order_id'] = order_id
    return redirect(url_for('shop.checkout_complete'), code=303)


@shop_bp.get('/checkout/complete')
def checkout_complete():
    order_id = session.get('checkout_order_id')
    if order_id is None:
        return redirect(url_for('shop.cart'))

    account_id = g.account['id'] if g.account is not None else None
    receipt = models.get_order_receipt(order_id, account_id)
    if receipt is None:
        session.pop('checkout_order_id', None)
        return redirect(url_for('shop.cart'))

    response = make_response(render_template('order_receipt.html', confirmation=True, **receipt))
    response.cache_control.no_store = True
    return response