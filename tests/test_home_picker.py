"""Home recommendations share inventory, availability, and prices with the shop."""

import models


def test_home_picker_shows_current_price_and_link(client, app):
    with app.app_context():
        db = models.get_db()
        target = db.execute("SELECT id FROM products WHERE name LIKE 'Acer Aspire Lite%'").fetchone()
        with db:
            db.execute('UPDATE products SET price = ? WHERE id = ?', (35678.9, target['id']))

    page = client.get('/').get_data(as_text=True)
    assert all(f'data-use="{key}"' in page for key in ('study', 'work', 'game'))
    assert 'id="models"' in page
    assert 'id="home-product-search"' in page
    assert 'id="home-spotlight"' in page
    assert '35 678,9 грн' in page
    assert f'href="/catalog/{target["id"]}"' in page
    assert client.get(f'/catalog/{target["id"]}').status_code == 200


def test_home_picker_uses_an_available_alternative(client, app):
    with app.app_context():
        db = models.get_db()
        with db:
            db.execute("UPDATE products SET is_available=0 WHERE name LIKE 'Asus ROG Strix G16%'")

    page = client.get('/').get_data(as_text=True)
    picker = page.split('id="home-spotlight"')[0]
    assert 'ROG Strix G16' not in picker
    assert 'ROG Zephyrus G16' in picker


def test_home_picker_omits_unavailable_options_and_keeps_catalogue(client, app):
    with app.app_context():
        db = models.get_db()
        with db:
            db.execute(
                "UPDATE products SET is_available=0 WHERE category='Ноутбук' AND name NOT LIKE 'Acer Aspire Lite%'"
            )
    single = client.get('/').get_data(as_text=True)
    assert 'data-initial="study"' in single
    assert 'data-use="game"' not in single
    assert 'id="models"' not in single

    with app.app_context():
        db = models.get_db()
        with db:
            db.execute("UPDATE products SET is_available=0 WHERE category='Ноутбук'")
    empty = client.get('/').get_data(as_text=True)
    assert 'home-picker.js' not in empty
    assert 'data-fallback href="/catalog"' in empty
    assert 'id="home-product-search"' in empty