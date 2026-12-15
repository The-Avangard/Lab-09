from flask import Blueprint, jsonify, render_template, request

import models
from .auth import EMAIL_RE, valid_csrf_token


feedback_bp = Blueprint('feedback', __name__)


@feedback_bp.route('/feedback', methods=['GET', 'POST'])
@feedback_bp.route('/contacts', methods=['GET', 'POST'])
def contacts():
    if request.method == 'POST':
        if not valid_csrf_token(request.form.get('csrf_token')):
            return jsonify(error='Оновіть сторінку та повторіть дію.'), 400
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()

        # Перевіряємо дані на сервері: браузерну перевірку можна обійти.
        if not (1 <= len(name) <= 100 and 1 <= len(message) <= 2000
                and len(email) <= 254 and EMAIL_RE.fullmatch(email)):
            return jsonify({
                'error': 'Заповніть усі поля та вкажіть коректну електронну пошту.'
            }), 400

        models.add_feedback(name, email, message)
        return jsonify({
            'status': 'success',
            'message': 'Дякуємо! Ваше повідомлення надіслано.'
        }), 200

    return render_template('contacts.html')
