import os
import secrets
import sqlite3
from collections import Counter
from datetime import datetime

from flasgger import Swagger
from flask import Flask, make_response, render_template, session

import models
from routes import admin_bp, feedback_bp, shop_bp
from routes.auth import admin_page_denial, auth_bp, csrf_token, is_admin
from routes.api_orders import api_orders_bp
from routes.api_products import api_products_bp
from routes.shop import laptop_recommendations
from shop_options import rental_daily_rate


app = Flask(__name__)

database_path = os.environ.get('DATABASE')
# VS Code may retain the Docker-only value from .env after switching to a local run.
if not database_path or (os.name == 'nt' and database_path == '/app/data/database.db'):
    database_path = os.path.join(app.root_path, 'db.sqlite')
os.makedirs(os.path.dirname(os.path.abspath(database_path)), exist_ok=True)

app.config['DATABASE'] = database_path
secret_key = os.environ.get('SECRET_KEY', '').strip()
if secret_key in {'', 'dev-only-change-me', 'replace-with-a-long-random-secret'}:
    secret_key = secrets.token_hex(32)
app.config['SECRET_KEY'] = secret_key
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('SESSION_COOKIE_SECURE') == '1'
app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', '0').strip().lower() in {
    '1', 'true', 'yes', 'on'
}

app.teardown_appcontext(models.close_db)

with app.app_context():
    models.init_db()

app.register_blueprint(auth_bp)
app.register_blueprint(feedback_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(shop_bp)
app.register_blueprint(api_orders_bp)
app.register_blueprint(api_products_bp)

swagger = Swagger(
    app,
    config={
        'headers': [],
        'auth': {},
        'static_url_path': '/flasgger_static',
        'specs': [
            {
                'endpoint': 'api_spec',
                'route': '/apispec_1.json',
                'rule_filter': lambda rule: rule.rule.startswith(('/api/v1/', '/api/v2/')),
                'model_filter': lambda tag: True,
            }
        ],
        'swagger_ui': True,
        'specs_route': '/apidocs/',
    },
    template={
        'swagger': '2.0',
        'info': {
            'title': 'AVANGARD SHOP API',
            'description': 'REST API магазину AVANGARD SHOP, версії v1 та v2.',
            'version': '1.0.0',
        },
        'basePath': '/',
        'schemes': ['http'],
        'consumes': ['application/json'],
        'produces': ['application/json'],
    },
)


@app.template_filter('money')
def money(value):
    return f'{value:.2f} грн'


@app.context_processor
def inject_globals():
    return {
        'current_year': datetime.now().year,
        'cart_count': sum(session.get('cart', {}).values()),
        'is_admin': is_admin(),
        'csrf_token': csrf_token,
    }


@app.route('/')
def home():
    products = models.get_products()
    choices = (
        ('Ноутбук', 'rog zephyrus g16'),
        ('Приставка', 'playstation 5 slim blu-ray'),
        ('Навушники', 'logitech g435'),
        ('Ігри для PS4', 'sonic racing'),
    )
    featured = []
    for category, model in choices:
        candidates = [product for product in products if product['category'] == category]
        if candidates:
            featured.append(next(
                (product for product in candidates if model in product['name'].casefold()),
                candidates[0],
            ))

    rental_product = next((product for product in featured if product['category'] == 'Приставка'), None)
    return render_template(
        'index.html',
        laptops=laptop_recommendations(products),
        featured=featured,
        rental_product=rental_product,
        rental_rate=rental_daily_rate(rental_product) if rental_product else None,
    )


@app.get('/health')
def health():
    """Report application and SQLite availability for container health checks."""
    try:
        models.get_db().execute('SELECT 1')
    except sqlite3.Error:
        return {'status': 'unhealthy', 'database': 'unavailable'}, 503

    return {'status': 'healthy', 'database': 'connected'}, 200


@app.route('/api-demo')
def api_demo():
    """Сторінка адміністратора для демонстрації роботи з REST API."""
    denial = admin_page_denial()
    if denial is not None:
        return denial
    response = make_response(render_template(
        'api-demo.html',
        product_categories=models.PRODUCT_CATEGORIES,
    ))
    response.cache_control.no_store = True
    return response


@app.route('/categories')
def categories():
    products = models.get_products()
    category_counts = Counter(product['category'] for product in products)
    category_images = {}
    for product in products:
        if product['image_url']:
            category_images.setdefault(product['category'], product['image_url'])
    return render_template(
        'categories.html',
        category_groups=models.CATALOG_CATEGORY_GROUPS,
        category_counts=category_counts,
        category_images=category_images,
    )


@app.route('/about')
def about():
    return render_template('about.html')


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', '5000')),
        debug=app.config['DEBUG'],
        use_reloader=False,
    )