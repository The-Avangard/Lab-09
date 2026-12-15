import re

import pytest

import models


def token(page):
    match = re.search(r'name="csrf_token" value="([^"]+)"', page)
    assert match
    return match.group(1)


def test_similar_and_recent_products_are_shown_and_history_can_be_cleared(client, app):
    with app.app_context():
        products = models.get_products()
        first = products[0]
        second = next(item for item in products if item['category'] != first['category'])
        alternatives = models.get_alternatives(second)
        assert alternatives
        same_category_ids = {
            item['id'] for item in models.get_products(category=second['category'])
        } - {second['id']}
        assert {item['id'] for item in alternatives} <= same_category_ids

    client.get(f"/catalog/{first['id']}")
    page = client.get(f"/catalog/{second['id']}").get_data(as_text=True)
    assert 'data-picks="related"' in page
    assert any(item['name'] in page for item in alternatives)
    assert 'data-picks="recent"' in page
    assert first['name'] in page

    csrf = token(page)
    cleared = client.post(
        f"/catalog/{second['id']}/clear-history",
        data={'csrf_token': csrf},
    )
    assert cleared.status_code == 303
    assert 'data-picks="recent"' not in client.get(
        f"/catalog/{second['id']}"
    ).get_data(as_text=True)


def test_cart_promo_quote_checks_csrf_and_does_not_create_order(client, app):
    page = client.get('/catalog')
    csrf = token(page.get_data(as_text=True))
    assert client.post('/cart/add/1', data={'csrf_token': csrf}).status_code == 302

    with app.app_context():
        product = dict(models.get_product(1))
        order_count = len(models.get_orders())

    bad_csrf = client.post('/cart/promo', data={'promo_code': 'AVANGARD10'})
    assert bad_csrf.status_code == 400

    result = client.post('/cart/promo', data={
        'csrf_token': csrf,
        'promo_code': ' avangard10 ',
        'quantity_1': '2',
    })
    assert result.status_code == 200
    assert result.json['subtotal'] == round(product['price'] * 2 * 100)
    assert result.json['discount'] == round(product['price'] * 2 * 10)

    invalid = client.post('/cart/promo', data={
        'csrf_token': csrf,
        'promo_code': 'NOT-A-REAL-CODE',
        'quantity_1': '1',
    })
    assert invalid.status_code == 400
    assert 'error' in invalid.json

    with app.app_context():
        assert len(models.get_orders()) == order_count
    with client.session_transaction() as session:
        assert session['cart'] == {'1': 1}

    checkout = client.get('/cart').get_data(as_text=True)
    assert 'data-quote=' in checkout
    assert 'data-discount-row' in checkout


def test_cart_mutations_require_csrf(client):
    client.post('/cart/add/1')
    with client.session_transaction() as session:
        assert session.get('cart') is None

    page = client.get('/catalog').get_data(as_text=True)
    csrf = token(page)
    assert client.post(
        '/cart/add/1',
        data={'csrf_token': csrf},
    ).status_code == 302
    assert client.post('/cart/update/1', data={'quantity': '4'}).status_code == 400
    assert client.post('/cart/remove/1').status_code == 400

    assert client.post('/cart/update/1', data={
        'quantity': '4',
        'csrf_token': csrf,
    }).status_code == 302

    with client.session_transaction() as session:
        assert session['cart'] == {'1': 4}


def test_repeat_order_is_private_and_uses_current_catalog_prices(client, app):
    with app.app_context():
        product = dict(models.get_product(1))
        account_id = models.add_account(
            'Test Buyer', 'repeat@example.test', 'unused'
        )
        order_id = models.create_order(
            'Test Buyer',
            'repeat@example.test',
            'Test address',
            {product['id']: 2},
            account_id=account_id,
        )

    assert client.post(
        f'/account/orders/{order_id}/repeat',
        data={'csrf_token': 'invalid'},
    ).status_code in (302, 303)

    with client.session_transaction() as session:
        session['account_id'] = account_id

    page = client.get(f'/account/orders/{order_id}').get_data(as_text=True)
    csrf = token(page)
    assert 'Повторити замовлення' in page

    rejected = client.post(f'/account/orders/{order_id}/repeat')
    assert rejected.status_code == 400
    response = client.post(
        f'/account/orders/{order_id}/repeat',
        data={'csrf_token': csrf},
    )
    assert response.status_code == 303
    assert response.location == '/cart'

    cart = client.get('/cart').get_data(as_text=True)
    assert product['name'] in cart
    assert 'value="2"' in cart
    assert 'data-line-total' in cart

    with app.app_context():
        other_account_id = models.add_account(
            'Other Buyer', 'other@example.test', 'unused'
        )
    other = app.test_client()
    with other.session_transaction() as session:
        session['account_id'] = other_account_id
    assert other.post(
        f'/account/orders/{order_id}/repeat',
        data={'csrf_token': token(other.get('/catalog').get_data(as_text=True))},
    ).status_code == 404


@pytest.mark.parametrize(
    'data',
    [
        {'name': 'A' * 101, 'email': 'buyer@example.test', 'message': 'Hello'},
        {'name': 'Buyer', 'email': 'bad', 'message': 'Hello'},
        {'name': 'Buyer', 'email': 'buyer@example.test', 'message': 'M' * 2001},
    ],
)
def test_feedback_rejects_invalid_fields(client, app, data):
    page = client.get('/contacts').get_data(as_text=True)
    response = client.post(
        '/contacts',
        data={**data, 'csrf_token': token(page)},
    )
    assert response.status_code == 400
    with app.app_context():
        assert models.get_feedback() == []


def test_feedback_requires_csrf_and_saves_valid_message(client, app):
    data = {
        'name': 'Test Buyer',
        'email': 'buyer@example.test',
        'message': 'Please contact me',
    }
    assert client.post('/contacts', data=data).status_code == 400

    page = client.get('/contacts').get_data(as_text=True)
    response = client.post(
        '/contacts',
        data={**data, 'csrf_token': token(page)},
    )
    assert response.status_code == 200
    assert response.json['status'] == 'success'
    with app.app_context():
        assert len(models.get_feedback()) == 1
