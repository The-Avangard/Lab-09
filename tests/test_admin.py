"""Admin forms use a session and a separate form token."""
from datetime import date, timedelta

import pytest

import models


def submit(client, path, **fields):
    return client.post(
        '/admin/' + path,
        data={'csrf_token': 'test-csrf-token', **fields}
    )


@pytest.mark.parametrize(
    'page',
    ['', 'products', 'clients', 'promos', 'rentals']
)
def test_admin_pages_are_private_and_not_cached(
    admin_client, app, page
):
    url = '/admin/' + page

    assert app.test_client().get(url).status_code in (
        302, 303, 403
    )

    response = admin_client.get(url)

    assert response.status_code == 200
    assert response.cache_control.no_store


def test_product_lifecycle(admin_client, app):
    data = dict(
        category='Ноутбук',
        name='Lab notebook',
        price='16500,50'
    )

    assert submit(
        admin_client, 'products/new', **data
    ).status_code == 302

    with app.app_context():
        product, = models.get_products(query=data['name'])
        pid = product['id']

        assert product['price'] == 16500.5

    data['price'] = '15000'

    assert submit(
        admin_client,
        f'products/{pid}/edit',
        **data
    ).status_code == 302

    with app.app_context():
        assert models.get_product(pid)['price'] == 15000

    assert submit(
        admin_client,
        f'products/{pid}/delete'
    ).status_code == 302

    with app.app_context():
        assert models.get_product(pid) is None


@pytest.mark.parametrize('price', ['-1', 'nan', 'inf', 'abc'])
def test_invalid_price_keeps_original_record(
    admin_client, app, price
):
    with app.app_context():
        original = dict(models.get_product(1))

    response = submit(
        admin_client,
        'products/1/edit',
        category='Ноутбук',
        name='Rejected',
        price=price
    )

    assert response.status_code == 200
    assert 'Ціна має бути' in response.get_data(as_text=True)

    with app.app_context():
        assert dict(models.get_product(1)) == original


def test_delete_requires_form_token(admin_client, app):
    response = admin_client.post(
        '/admin/products/1/delete'
    )

    assert response.status_code == 400

    with app.app_context():
        assert models.get_product(1) is not None


def test_order_rejects_unknown_status_after_update(
    admin_client, app
):
    response = admin_client.post(
        '/api/v1/orders',
        json={
            'customer_name': 'Test Client',
            'email': 'client@example.test',
            'address': 'Луцьк, вул. Тестова, 1',
            'items': [
                {
                    'product_id': 1,
                    'quantity': 1
                }
            ],
        }
    )

    assert response.status_code == 201

    with app.app_context():
        order, = models.get_orders()
        oid = order['id']

    for status in ('В обробці', 'unknown'):
        assert submit(
            admin_client,
            f'orders/{oid}/status',
            status=status
        ).status_code == 302

        with app.app_context():
            assert models.get_order(oid)['status'] == 'В обробці'


def test_rental_rejects_invalid_status_and_missing_id(
    admin_client, app
):
    start = date.today() + timedelta(days=1)

    with app.app_context():
        models.create_rental_request(
            1,
            'Test Client',
            '+380500000000',
            start,
            start + timedelta(days=2)
        )

        rental, = models.get_rental_requests()
        rid = rental['id']

    assert submit(
        admin_client,
        f'rentals/{rid}/status',
        status='unknown'
    ).status_code == 303

    assert submit(
        admin_client,
        f'rentals/{rid + 1}/status',
        status='confirmed'
    ).status_code == 404

    with app.app_context():
        current, = models.get_rental_requests()
        assert current['status'] == 'pending'


def test_promo_form_creates_and_edits_a_discount(
    admin_client, app
):
    page = admin_client.get('/admin/promos/new')

    assert page.status_code == 200

    for field in (
        'csrf_token',
        'code',
        'discount_percent',
        'is_active'
    ):
        assert f'name="{field}"' in page.get_data(as_text=True)

    assert 'name="category"' not in page.get_data(as_text=True)

    data = dict(
        code='LAB9CHECK',
        discount_percent='15',
        is_active='on'
    )

    assert submit(
        admin_client,
        'promos/new',
        **data
    ).status_code == 302

    with app.app_context():
        promo = models.get_promo_code('LAB9CHECK')
        assert promo['discount_percent'] == 15
        pid = promo['id']

    edit = f'promos/{pid}/edit'

    assert 'value="LAB9CHECK"' in admin_client.get(
        '/admin/' + edit
    ).get_data(as_text=True)

    assert submit(
        admin_client,
        edit,
        **{**data, 'discount_percent': '25'}
    ).status_code == 302

    with app.app_context():
        assert models.get_promo_code(
            'LAB9CHECK'
        )['discount_percent'] == 25