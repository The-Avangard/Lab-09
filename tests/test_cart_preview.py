import re

import pytest

import models


PREVIEW_HEADERS = {'X-Cart-Preview': '1'}


@pytest.mark.parametrize('entry', ['/catalog', '/catalog/1'])
def test_cart_preview_adds_items_and_keeps_the_cart_in_sync(client, app, entry):
    page = client.get(entry).get_data(as_text=True)
    token = re.search(r'name="csrf_token" value="([^"]+)"', page)[1]
    form = {'csrf_token': token}
    assert client.post('/cart/add/1', headers=PREVIEW_HEADERS).status_code == 400

    result = client.post('/cart/add/1', headers=PREVIEW_HEADERS, data=form)
    assert result.status_code == 200
    assert result.cache_control.no_store
    preview = result.get_json()
    assert preview['cart_count'] == 1
    assert 'Загальна сума' in preview['html']
    assert 'action="/cart/remove/1"' in preview['html']
    assert 'action="/cart/add/1"' not in preview['html']

    added = client.post('/cart/add/2', headers=PREVIEW_HEADERS, data=form).get_json()
    assert added['cart_count'] == 2
    assert 'action="/cart/remove/2"' in added['html']
    assert 'action="/cart/add/2"' not in added['html']
    assert 'name="quantity_2"' in client.get('/cart').get_data(as_text=True)

    removed = client.post('/cart/remove/1', headers=PREVIEW_HEADERS, data=form).get_json()
    assert removed['cart_count'] == 1
    assert 'action="/cart/remove/1"' not in removed['html']
    with app.app_context():
        assert models.get_product(1) is not None


def test_buy_button_keeps_form_fallback(client):
    page = client.get('/catalog/1').get_data(as_text=True)
    token = re.search(r'name="csrf_token" value="([^"]+)"', page)[1]
    response = client.post('/cart/add/1', data={'return_to': 'product', 'csrf_token': token})
    assert response.status_code == 302
    assert response.location == '/catalog/1'
    assert 'name="quantity_1"' in client.get('/cart').get_data(as_text=True)