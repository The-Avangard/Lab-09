from html.parser import HTMLParser

import pytest


class LocalAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == 'link' and attrs.get('rel') == 'stylesheet':
            url = attrs.get('href')
        elif tag in ('script', 'img'):
            url = attrs.get('src')
        else:
            return

        if url and url.startswith('/static/'):
            self.urls.add(url)


@pytest.mark.parametrize(
    'path',
    ['/', '/catalog', '/catalog/1', '/cart', '/rentals/1']
)
def test_storefront_has_all_local_assets(client, path):
    page = client.get(path)
    assert page.status_code == 200

    assets = LocalAssets()
    assets.feed(page.get_data(as_text=True))
    assert assets.urls, path

    for url in sorted(assets.urls):
        with client.get(url) as response:
            assert response.status_code == 200, (path, url)
            assert response.content_length, url


def test_rental_queue_opens_for_an_admin(admin_client):
    assert admin_client.get('/admin/rentals').status_code == 200