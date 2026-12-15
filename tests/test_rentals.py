from datetime import date, timedelta
import re

from werkzeug.security import generate_password_hash

import models
from shop_options import rental_daily_rate


def rental_form(client, *, offset=1, days=3, phone='050 000 00 00'):
    response = client.get('/rentals/1')
    token = re.search(r'name="csrf_token" value="([^"]+)"', response.get_data(as_text=True))[1]
    pickup = date.today() + timedelta(days=offset)
    return {
        'csrf_token': token,
        'customer_name': 'Тестовий покупець',
        'phone': phone,
        'pickup_date': pickup.isoformat(),
        'return_date': (pickup + timedelta(days=days)).isoformat(),
    }


def test_guest_rental_uses_the_catalog_rate_and_validates_dates(client, app):
    catalog = client.get('/rentals?category=Ноутбук', follow_redirects=True)
    assert catalog.request.path == '/catalog'
    assert catalog.request.args['category'] == 'Ноутбук'
    assert 'href="/rentals' not in catalog.get_data(as_text=True)
    detail = client.get('/catalog/1').get_data(as_text=True)
    assert 'class="product-rental-action" href="/rentals/1"' in detail
    assert 'Перейти до кошика' not in detail
    data = rental_form(client)
    assert client.post('/rentals/1', data={**data, 'csrf_token': ''}).status_code == 400
    invalid = client.post('/rentals/1', data={**data, 'return_date': data['pickup_date']})
    assert invalid.status_code == 400
    assert 'id="return_date-error"' in invalid.get_data(as_text=True)
    result = client.post('/rentals/1', data={**data, 'total_price': '1'}, follow_redirects=True)
    assert 'Заявку на оренду №1 прийнято' in result.get_data(as_text=True)
    assert client.post('/rentals/1', data=data).status_code == 400
    with app.app_context():
        rental, = models.get_rental_requests()
        assert rental['account_id'] is None
        assert rental['phone'] == '+380500000000'
        product = models.get_product(1)
        assert rental['daily_rate'] == rental_daily_rate(product)
        assert rental['total_price'] == rental['daily_rate'] * 3
        assert rental['status'] == 'pending'
        assert not models.get_orders()


def test_admin_can_confirm_a_rental_without_overlapping_reservations(admin_client, app):
    guest = app.test_client()
    first = rental_form(guest)
    overlapping = rental_form(guest, offset=2, phone='067 000 00 00')
    next_period = rental_form(guest, offset=4, phone='093 000 00 00')
    for form in (first, overlapping, next_period):
        assert guest.post('/rentals/1', data=form).status_code == 303
    assert guest.post('/admin/rentals/1/status', data={'status': 'confirmed'}).status_code == 403
    assert admin_client.post('/admin/rentals/1/status', data={'status': 'confirmed'}).status_code == 400

    def confirm(rental_id):
        return admin_client.post(
            f'/admin/rentals/{rental_id}/status',
            data={'status': 'confirmed', 'csrf_token': 'test-csrf-token'},
            follow_redirects=True,
        )

    assert 'Статус заявки №1 оновлено' in confirm(1).get_data(as_text=True)
    assert 'На цей період уже є підтверджена оренда' in confirm(2).get_data(as_text=True)
    assert 'Статус заявки №3 оновлено' in confirm(3).get_data(as_text=True)
    assert guest.post('/rentals/1', data=rental_form(guest, offset=3, phone='066 000 00 00')).status_code == 400


def test_only_the_signed_in_customer_sees_their_rental(client, app):
    with app.app_context():
        account_id = models.add_account('Покупець', 'rental@example.test', generate_password_hash('test-rental-password'))
        other_id = models.add_account('Інший покупець', 'other-rental@example.test', 'unused')
    assert client.get('/account/rentals').location == '/account/login'
    with client.session_transaction() as session:
        session['account_id'] = account_id
    result = client.post('/rentals/1', data=rental_form(client), follow_redirects=True)
    assert result.request.path == '/account/rentals'
    assert 'На розгляді' in result.get_data(as_text=True)
    with client.session_transaction() as session:
        session['account_id'] = other_id
    assert 'На розгляді' not in client.get('/account/rentals').get_data(as_text=True)