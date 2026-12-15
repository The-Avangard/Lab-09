import json
import re

import pytest
from werkzeug.security import check_password_hash

import models


TEST_PASSWORD = 'test-only-long-password'


def form_token(response):
    match = re.search(r'name="csrf_token" value="([^"]+)"', response.get_data(as_text=True))
    assert match is not None
    return match[1]


def register_customer(client, path='/account/register', **overrides):
    data = {
        'name': 'Тестовий покупець',
        'email': ' Customer@Example.Test ',
        'password': TEST_PASSWORD,
        'confirm_password': TEST_PASSWORD,
        'csrf_token': form_token(client.get(path)),
    }
    data.update(overrides)
    return client.post(path, data=data)


def test_registration_creates_customer_and_preserves_cart(client, app):
    with client.session_transaction() as session:
        session['cart'] = {'1': 2}
    response = register_customer(client, role='admin')
    assert (response.status_code, response.location) == (303, '/account')
    with app.app_context():
        credentials = models.get_account_credentials('customer@example.test')
        assert credentials['role'] == 'customer'
        assert credentials['password_hash'] != TEST_PASSWORD
        assert check_password_hash(credentials['password_hash'], TEST_PASSWORD)
    profile = client.get('/account')
    assert 'Тестовий покупець' in profile.get_data(as_text=True)
    with client.session_transaction() as session:
        assert session['cart'] == {'1': 2}


def test_registration_and_session_changes_require_valid_csrf(client):
    assert register_customer(client, csrf_token='підроблений').status_code == 400
    mismatched = register_customer(client, confirm_password='different password')
    assert mismatched.status_code == 400
    assert 'id="confirm_password-error"' in mismatched.get_data(as_text=True)
    assert register_customer(client).status_code == 303
    assert client.post('/account/logout').status_code == 400
    token = form_token(client.get('/account'))
    assert client.post('/account/logout', data={'csrf_token': token}).status_code == 303
    duplicate = register_customer(client)
    assert duplicate.status_code == 409
    assert 'id="email-error"' in duplicate.get_data(as_text=True)
    login = client.get('/account/login')
    data = {'email': 'CUSTOMER@example.test', 'csrf_token': form_token(login)}
    assert client.post('/account/login', data={**data, 'password': 'wrong'}).status_code == 400
    response = client.post('/account/login', data={**data, 'password': TEST_PASSWORD})
    assert (response.status_code, response.location) == (303, '/account')


@pytest.mark.parametrize('signed_in', [False, True])
def test_guest_and_customer_cannot_access_admin_surfaces(client, signed_in):
    if signed_in:
        assert register_customer(client).status_code == 303

    menu = client.get('/catalog').get_data(as_text=True)
    assert 'href="/admin/"' not in menu
    assert 'href="/api-demo"' not in menu

    expected = 403 if signed_in else 302
    for path in ('/admin/', '/admin/products', '/admin/clients', '/admin/promos', '/admin/orders/1', '/api-demo'):
        response = client.get(path)
        assert response.status_code == expected
        if not signed_in:
            assert response.location == '/account/login'
    assert client.post('/admin/orders/1/delete').status_code == 403

    api_status = 403 if signed_in else 401
    for version in ('v1', 'v2'):
        prefix = f'/api/{version}'
        assert client.get(f'{prefix}/products').status_code == 200
        assert client.post(f'{prefix}/products', json={}).status_code == api_status
        assert client.put(f'{prefix}/products/1', json={}).status_code == api_status
        assert client.delete(f'{prefix}/products/1').status_code == api_status
        assert client.get(f'{prefix}/orders').status_code == api_status
        assert client.get(f'{prefix}/orders/1').status_code == api_status
        assert client.patch(f'{prefix}/orders/1', json={}).status_code == api_status


def test_cli_provisions_admin_with_access_to_web_and_api(client, app):
    command = app.test_cli_runner().invoke(
        args=['create-admin', '--name', 'Test Admin', '--email', 'admin@example.test'],
        input=f'{TEST_PASSWORD}\n{TEST_PASSWORD}\n',
    )
    assert command.exit_code == 0, command.output
    token = form_token(client.get('/account/login'))
    response = client.post('/account/login', data={
        'email': 'admin@example.test', 'password': TEST_PASSWORD, 'csrf_token': token,
    })
    assert (response.status_code, response.location) == (303, '/admin/')
    assert client.get('/admin/').status_code == 200
    assert 'href="/admin/"' in client.get('/catalog').get_data(as_text=True)
    assert 'href="/api-demo"' in client.get('/admin/').get_data(as_text=True)
    assert 'id="addProductForm"' in client.get('/api-demo').get_data(as_text=True)
    assert client.get('/api/v2/orders').status_code == 200
    assert client.post('/admin/products/new', data={'csrf_token': token}).status_code == 400
    assert client.post('/api/v2/products', json={}).status_code == 403
    token = client.get('/account/csrf').get_json()['csrf_token']
    assert client.post(
        '/api/v2/products',
        headers={'X-CSRF-Token': token},
        json={'category': 'Ноутбук', 'name': 'Новий ноутбук', 'price': 15000},
    ).status_code == 201


def checkout_data(client, **overrides):
    cart = client.get('/cart')
    return {
        'csrf_token': form_token(cart),
        'customer_name': 'Тестовий покупець',
        'phone': '050 123 45 67',
        'address': 'Луцьк, відділення №1',
        **overrides,
    }


def test_guest_can_order_by_phone_and_admin_can_see_it(admin_client, app):
    guest = app.test_client()
    assert guest.post('/cart/add/1', data={'csrf_token': form_token(guest.get('/catalog'))}).status_code == 302
    data = checkout_data(guest)
    invalid = guest.post('/checkout', data={**data, 'phone': 'не телефон'})
    assert invalid.status_code == 400
    assert 'id="phone-error"' in invalid.get_data(as_text=True)
    result = guest.post('/checkout', data=data, follow_redirects=True)
    assert result.request.path == '/checkout/complete'
    assert result.cache_control.no_store
    receipt = result.get_data(as_text=True)
    assert 'Замовлення №1 оформлено' in receipt
    assert 'Товари в замовленні' in receipt
    assert 'Тестовий покупець' not in receipt
    assert 'Замовлення №1 оформлено' in guest.get('/checkout/complete').get_data(as_text=True)
    stranger = app.test_client()
    assert stranger.get('/checkout/complete?order_id=1').location == '/cart'

    with app.app_context():
        order = models.get_orders()[0]
        assert order['phone'] == '+380501234567'
        assert order['email'] == ''
        assert order['account_id'] is None
        assert order['client_id'] is None
    assert '+380501234567' in admin_client.get('/admin/orders/1').get_data(as_text=True)
    assert guest.get('/account').status_code == 302


def test_checkout_registration_returns_to_cart_and_history_is_private(client, app):
    assert client.post('/cart/add/1', data={'csrf_token': form_token(client.get('/catalog'))}).status_code == 302
    assert 'href="/account/login?next=cart"' in client.get('/cart').get_data(as_text=True)
    assert 'href="/account/register?next=cart"' in client.get('/account/login?next=cart').get_data(as_text=True)
    registered = register_customer(client, path='/account/register?next=cart')
    assert (registered.status_code, registered.location) == (303, '/cart')
    assert 'value="customer@example.test"' in client.get('/cart').get_data(as_text=True)
    result = client.post('/checkout', data=checkout_data(client), follow_redirects=True)
    assert result.request.path == '/checkout/complete'
    assert 'href="/account/orders/1"' in result.get_data(as_text=True)
    assert 'href="/account/orders/1"' in client.get('/account/orders').get_data(as_text=True)
    details = client.get('/account/orders/1')
    assert details.status_code == 200
    assert details.cache_control.no_store
    assert 'Луцьк, відділення №1' in details.get_data(as_text=True)

    other = app.test_client()
    assert register_customer(other, email='other@example.test').status_code == 303
    assert 'Замовлення №1' not in other.get('/account/orders').get_data(as_text=True)
    assert other.get('/account/orders/1').status_code == 404
    assert app.test_client().get('/account/orders/1').location == '/account/login'


def test_customer_sees_price_and_status_history_after_admin_changes(admin_client, app):
    customer = app.test_client()
    assert register_customer(customer).status_code == 303
    assert customer.post('/cart/add/1', data={'csrf_token': form_token(customer.get('/catalog'))}).status_code == 302
    response = customer.post('/checkout', data=checkout_data(customer, promo_code='AVANGARD10'))
    assert response.status_code == 303

    with app.app_context():
        order, items = models.get_order_details(1)
        assert order['discount_amount'] > 0
        initial_price = items[0]['unit_price']
        db = models.get_db()
        with db:
            db.execute('UPDATE products SET price = ? WHERE id = 1', (initial_price + 1000,))

    manual_status = admin_client.post(
        '/admin/orders/1/status', data={'status': 'В обробці', 'csrf_token': 'test-csrf-token'},
    )
    assert manual_status.status_code == 302
    for _ in range(2):
        assert admin_client.patch('/api/v2/orders/1', json={'status': 'Відправлено'}).status_code == 200

    detail = customer.get('/account/orders/1').get_data(as_text=True)
    history = detail.split('Історія статусів', 1)[1]
    assert 'AVANGARD10' in detail
    assert history.index('Нове') < history.index('В обробці') < history.index('Відправлено')
    assert history.count('Відправлено') == 1
    with app.app_context():
        assert models.get_order_receipt(1, order['account_id'])['items'][0]['unit_price'] == initial_price
        assert all(event['created_at'] for event in models.get_order_status_history(1))
        models.delete_order(1)
        assert not models.get_order_status_history(1)
    assert customer.get('/account/orders/1').status_code == 404
    assert customer.get('/checkout/complete').location == '/cart'


def test_existing_order_history_is_backfilled_without_guessing_status_time(client, app):
    with app.app_context():
        order_id = models.create_order('Тестовий гість', 'guest@example.test', 'Адреса', {1: 1})
        models.update_order_status(order_id, 'Доставлено')
        db = models.get_db()
        with db:
            db.execute('DELETE FROM order_status_events WHERE order_id = ?', (order_id,))

        models.init_db()
        models.init_db()
        history = models.get_order_status_history(order_id)
        assert [(event['status'], event['created_at']) for event in history] == [('Доставлено', None)]


def test_cabinet_saves_profile_and_prefills_checkout(client, app):
    assert client.get('/account/orders').location == '/account/login'
    assert client.post('/account/profile', data={'name': 'Тестовий гість'}).location == '/account/login'
    assert register_customer(client).status_code == 303
    token = form_token(client.get('/account?edit=profile'))
    assert client.post('/account/profile', data={'name': 'Оновлений покупець'}).status_code == 400
    invalid = client.post('/account/profile', data={
        'csrf_token': token, 'name': 'Оновлений покупець', 'phone': 'не телефон',
    })
    assert invalid.status_code == 400
    assert 'id="phone-error"' in invalid.get_data(as_text=True)
    updated = client.post('/account/profile', data={
        'csrf_token': token, 'name': 'Оновлений покупець', 'phone': '050 000 00 00',
    })
    assert (updated.status_code, updated.location) == (303, '/account')
    delivery = client.post('/account/delivery', data={
        'csrf_token': token, 'delivery_method': 'courier',
        'delivery_city': 'Луцьк', 'delivery_address': 'Тестова вулиця, 1',
    })
    assert delivery.status_code == 303
    profile = client.get('/account').get_data(as_text=True)
    assert 'Оновлений покупець' in profile and 'Тестова вулиця, 1' in profile
    assert client.post('/cart/add/1', data={'csrf_token': form_token(client.get('/catalog'))}).status_code == 302
    checkout = client.get('/cart').get_data(as_text=True)
    assert 'value="+380500000000"' in checkout
    assert 'value="courier" selected' in checkout
    assert 'value="Луцьк"' in checkout
    assert 'Тестова вулиця, 1' in checkout
    other = app.test_client()
    assert register_customer(other, email='other-cabinet@example.test').status_code == 303
    assert 'Тестова вулиця, 1' not in other.get('/account').get_data(as_text=True)


def test_cart_checkout_records_delivery_recipient_and_protection(admin_client, app):
    guest = app.test_client()
    assert guest.get('/catalog/1').status_code == 200
    assert guest.post('/cart/add/1', data={'csrf_token': form_token(guest.get('/catalog'))}).status_code == 302
    assert guest.post('/cart/add/2', data={'csrf_token': form_token(guest.get('/catalog'))}).status_code == 302
    data = checkout_data(
        guest, quantity_1='2', protection_1_breakdown='1',
        delivery_method='pickup', address='', promo_code='AVANGARD10',
        recipient_name='Інший Покупець', recipient_phone='067 123 45 67',
    )
    updated = guest.post('/checkout', data={**data, 'cart_action': 'remove:2'})
    assert updated.status_code == 200
    assert 'id="qty-2"' not in updated.get_data(as_text=True)
    assert 'id="qty-1"' in updated.get_data(as_text=True)
    assert 'Інший Покупець' in updated.get_data(as_text=True)
    assert guest.post('/checkout', data=data).status_code == 303

    with app.app_context():
        order, items = models.get_order_details(1)
        pickup = json.loads(order['checkout_details'])
        assert pickup['delivery'] == 'Самовивіз у Луцьку'
        assert pickup['recipient_phone'] == '+380671234567'
        assert 'Port City' in order['address']
        assert len(items) == 1
        assert items[0]['quantity'] == 2
        assert json.loads(items[0]['protection'])[0]['price'] == 3199
        assert order['total_price'] == pytest.approx(items[0]['subtotal'] * .9 + 3199 * 2)
    admin_details = admin_client.get('/admin/orders/1').get_data(as_text=True)
    assert 'Інший Покупець' in admin_details
    assert 'Захист від поломок' in admin_details


def test_guest_can_request_installments_from_desktop_product(admin_client, app):
    guest = app.test_client()
    with app.app_context():
        product = models.get_products(category='Стаціонарний ПК')[0]
        product_id = product['id']
    detail = guest.get(f'/catalog/{product_id}')
    token = form_token(detail)
    path = f'/cart/add/{product_id}'
    assert guest.post(path, data={"csrf_token": token}).status_code == 302
    added = guest.post(path, data={'csrf_token': token, 'installments_count': '12'})
    assert (added.status_code, added.location) == (303, '/cart')
    cart_page = guest.get('/cart').get_data(as_text=True)
    assert 'value="installments" selected' in cart_page
    assert 'value="12" selected' in cart_page
    with guest.session_transaction() as session:
        assert session['cart'] == {str(product_id): 1}

    fields = checkout_data(guest, payment_method='installments', installments_count='12', promo_code='AVANGARD10')
    rejected = guest.post('/checkout', data={**fields, 'installments_count': '5'})
    assert rejected.status_code == 400
    assert 'id="installments_count-error"' in rejected.get_data(as_text=True)
    response = guest.post('/checkout', data=fields, follow_redirects=True)
    assert 'Заявку на оплату частинами' in response.get_data(as_text=True)
    with app.app_context():
        order = models.get_order(1)
        details = json.loads(order['checkout_details'])
        plan = details['installments']
        assert plan['count'] == 12
        assert plan['payment_cents'] * 11 + plan['last_payment_cents'] == round(order['total_price'] * 100)
        assert order['total_price'] == pytest.approx(product['price'] * .9)
    admin_details = admin_client.get('/admin/orders/1').get_data(as_text=True)
    assert 'Заявка на оплату частинами' in admin_details
    assert 'Кількість платежів — 12' in admin_details
