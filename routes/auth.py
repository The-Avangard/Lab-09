"""Account sessions and administrator provisioning."""

import re
import secrets
from functools import wraps

import click
from flask import (
    Blueprint, abort, flash, g, jsonify, make_response, redirect, render_template,
    request, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import models
from shop_options import DELIVERY_METHODS, PICKUP_ADDRESS, RENTAL_STATUSES
from .api_common import api_error


auth_bp = Blueprint('auth', __name__, url_prefix='/account', cli_group=None)
EMAIL_RE = re.compile(r'[^@\s]+@[^@\s]+\.[^@\s]+')
MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 128
DUMMY_PASSWORD_HASH = generate_password_hash(secrets.token_urlsafe(32))


@auth_bp.before_app_request
def load_account():
    g.account = None
    account_id = session.get('account_id')
    if account_id is not None:
        g.account = models.get_account(account_id)
        if g.account is None:
            session.pop('account_id', None)
            session.pop('csrf_token', None)


@auth_bp.after_request
def prevent_account_caching(response):
    response.cache_control.no_store = True
    return response


def is_admin():
    account = g.get('account')
    return account is not None and account['role'] == 'admin'


def admin_page_denial():
    if is_admin():
        return None
    if g.account is None and request.method in {'GET', 'HEAD'}:
        return redirect(url_for('auth.login'))
    abort(403, description='Ця сторінка доступна лише адміністратору.')


def csrf_token():
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_urlsafe(32)
    return session['csrf_token']


def valid_csrf_token(candidate):
    expected = session.get('csrf_token')
    return bool(
        expected and candidate and secrets.compare_digest(expected.encode(), candidate.encode())
    )


def require_form_csrf():
    if not valid_csrf_token(request.form.get('csrf_token')):
        abort(400, description='Оновіть сторінку та повторіть дію.')


def admin_api_required(view):
    @wraps(view)
    def protected_view(*args, **kwargs):
        if g.account is None:
            return api_error('Увійдіть в обліковий запис адміністратора.', 401)
        if not is_admin():
            return api_error('Ця дія доступна лише адміністратору.', 403)
        if request.method not in {'GET', 'HEAD'}:
            if not valid_csrf_token(request.headers.get('X-CSRF-Token')):
                return api_error('Потрібен дійсний токен X-CSRF-Token.', 403)

        response = make_response(view(*args, **kwargs))
        response.cache_control.no_store = True
        return response

    return protected_view


def account_errors(name, email, password):
    errors = {}
    if not 2 <= len(name) <= 80:
        errors['name'] = 'Вкажіть ім’я довжиною від 2 до 80 символів.'
    if len(email) > 254 or not EMAIL_RE.fullmatch(email):
        errors['email'] = 'Вкажіть коректну електронну адресу.'
    if not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
        errors['password'] = f'Пароль має містити від {MIN_PASSWORD_LENGTH} до {MAX_PASSWORD_LENGTH} символів.'
    return errors


def start_session(account_id):
    cart = session.get('cart')
    cart_installments = session.get('cart_installments')
    session.clear()
    if cart:
        session['cart'] = cart
        if cart_installments:
            session['cart_installments'] = cart_installments
    session['account_id'] = account_id


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    return_to_cart = request.args.get('next') == 'cart'
    destination = 'shop.cart' if return_to_cart else 'auth.account'
    if g.account is not None:
        return redirect(url_for(destination))

    name = email = ''
    errors = {}
    status = 200
    if request.method == 'POST':
        require_form_csrf()
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        errors = account_errors(name, email, password)
        if password != request.form.get('confirm_password', ''):
            errors['confirm_password'] = 'Паролі мають збігатися.'
        status = 400
        if not errors:
            account_id = models.add_account(name, email, generate_password_hash(password))
            if account_id is not None:
                start_session(account_id)
                return redirect(url_for(destination), code=303)
            errors['email'] = 'Ця адреса вже зареєстрована. Увійдіть за допомогою свого пароля.'
            status = 409

    return render_template(
        'auth/form.html', register=True, name=name, email=email, errors=errors,
        return_to_cart=return_to_cart,
    ), status


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    return_to_cart = request.args.get('next') == 'cart'
    destination = 'shop.cart' if return_to_cart else 'auth.account'
    if g.account is not None:
        return redirect(url_for(destination))

    email = ''
    error = None
    if request.method == 'POST':
        require_form_csrf()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        if len(email) <= 254 and 0 < len(password) <= MAX_PASSWORD_LENGTH:
            account = models.get_account_credentials(email)
            password_hash = account['password_hash'] if account else DUMMY_PASSWORD_HASH
            if check_password_hash(password_hash, password) and account is not None:
                start_session(account['id'])
                if not return_to_cart and account['role'] == 'admin':
                    destination = 'admin.admin'
                return redirect(url_for(destination), code=303)
        error = 'Невірна електронна адреса або пароль.'

    return render_template(
        'auth/form.html', email=email, error=error, errors={}, return_to_cart=return_to_cart,
    ), 400 if error else 200


@auth_bp.get('')
def account():
    if g.account is None:
        return redirect(url_for('auth.login'))
    return render_account_profile(edit=request.args.get('edit'))


def render_account_profile(edit=None, values=None, errors=None):
    return render_template(
        'auth/account.html', section='profile', edit=edit, values=values or dict(g.account),
        errors=errors or {}, delivery_methods=DELIVERY_METHODS, pickup_address=PICKUP_ADDRESS,
    ), 400 if errors else 200


@auth_bp.post('/profile')
def update_profile():
    if g.account is None:
        return redirect(url_for('auth.login'), code=303)
    require_form_csrf()
    name = request.form.get('name', '').strip()
    phone = request.form.get('phone', '').strip()
    errors = {}
    if not 2 <= len(name) <= 80:
        errors['name'] = 'Вкажіть ім’я довжиною від 2 до 80 символів.'
    if phone:
        try:
            phone = models.normalize_order_phone(phone)
        except ValueError as error:
            errors['phone'] = str(error)
    if errors:
        return render_account_profile('profile', {**dict(g.account), 'name': name, 'phone': phone}, errors)
    models.update_account_profile(g.account['id'], name, phone)
    flash('Особисті дані збережено.', 'success')
    return redirect(url_for('auth.account'), code=303)


@auth_bp.post('/delivery')
def update_delivery():
    if g.account is None:
        return redirect(url_for('auth.login'), code=303)
    require_form_csrf()
    method = request.form.get('delivery_method', '')
    city = request.form.get('delivery_city', '').strip()
    address = request.form.get('delivery_address', '').strip()
    errors = {}
    if method and method not in DELIVERY_METHODS:
        errors['delivery_method'] = 'Оберіть спосіб отримання.'
    elif method in ('branch', 'courier'):
        if not 2 <= len(city) <= 100:
            errors['delivery_city'] = 'Вкажіть місто довжиною від 2 до 100 символів.'
        if not 1 <= len(address) <= 390:
            errors['delivery_address'] = 'Вкажіть відділення або адресу доставки.'
    else:
        city, address = '', ''
    if errors:
        values = {**dict(g.account), 'delivery_method': method, 'delivery_city': city, 'delivery_address': address}
        return render_account_profile('delivery', values, errors)
    models.update_account_delivery(g.account['id'], method, city, address)
    flash('Дані доставки збережено.', 'success')
    return redirect(url_for('auth.account'), code=303)


@auth_bp.get('/orders')
def account_orders():
    if g.account is None:
        return redirect(url_for('auth.login'))
    return render_template(
        'auth/account.html', section='orders', orders=models.get_account_orders(g.account['id']),
    )


@auth_bp.get('/rentals')
def account_rentals():
    if g.account is None:
        return redirect(url_for('auth.login'))
    return render_template(
        'auth/account.html', section='rentals', rentals=models.get_rental_requests(g.account['id']),
        rental_statuses=RENTAL_STATUSES,
    )


@auth_bp.get('/orders/<int(min=1,max=9223372036854775807):order_id>')
def account_order_details(order_id):
    if g.account is None:
        return redirect(url_for('auth.login'))

    receipt = models.get_order_receipt(order_id, g.account['id'])
    if receipt is None:
        abort(404)
    return render_template(
        'order_receipt.html', confirmation=False,
        status_history=models.get_order_status_history(order_id), **receipt,
    )


@auth_bp.post('/logout')
def logout():
    require_form_csrf()
    session.clear()
    return redirect(url_for('home'), code=303)


@auth_bp.get('/csrf')
def api_csrf():
    if g.account is None:
        return jsonify(error='Спочатку увійдіть.'), 401
    if not is_admin():
        return jsonify(error='Потрібен доступ адміністратора.'), 403
    return jsonify(csrf_token=csrf_token())


@auth_bp.cli.command('create-admin')
@click.option('--name', prompt='Ім’я адміністратора')
@click.option('--email', prompt='Електронна адреса')
@click.password_option(prompt='Пароль адміністратора')
def create_admin(name, email, password):
    """Create an administrator for the configured database."""
    name, email = name.strip(), email.strip().lower()
    errors = account_errors(name, email, password)
    if errors:
        raise click.ClickException(next(iter(errors.values())))
    account_id = models.add_account(name, email, generate_password_hash(password), role='admin')
    if account_id is None:
        raise click.ClickException('Акаунт із цією адресою вже існує.')
    click.echo('Акаунт адміністратора створено.')
