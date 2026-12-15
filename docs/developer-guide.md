# Посібник розробника AVANGARD SHOP

**Лабораторна робота №9 · Основи програмної інженерії · ІПЗ-22**

Документ для розробників і тих, хто супроводжує Flask-застосунок. Інструкції перевірені за конфігурацією репозиторію; публічне розгортання описано окремо у [docs/deploy.md](deploy.md).

## 1. Передумови

- Git і доступ до [The-Avangard/Lab-09](https://github.com/The-Avangard/Lab-09).
- Python **3.13** (основна версія Docker і GitHub Actions); для Windows-розробки може використовуватися Python 3.14.
- `pip` та термінал PowerShell / Bash.
- За потреби — Docker та Docker Compose.

Основні залежності в `requirements.txt`: Flask, Werkzeug, Jinja2, Flasgger та Gunicorn. Для тестів `requirements-dev.txt` містить `pytest` і `pytest-cov`.

## 2. Завантаження вихідного коду

```bash
git clone https://github.com/The-Avangard/Lab-09.git
cd Lab-09
```

Не комітьте локальні бази, `.env`, приватні ключі, cookie чи особисті дані користувачів.

## 3. Запуск без Docker: Windows PowerShell

Відкрийте PowerShell у папці репозиторію.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:DATABASE = Join-Path (Get-Location) 'data/dev.sqlite'
$env:SECRET_KEY = & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
$env:FLASK_DEBUG = '0'
$env:SESSION_COOKIE_SECURE = '0'
.\.venv\Scripts\python.exe -m flask --app app run --host 127.0.0.1 --port 5000
```

Відкрийте:

- <http://127.0.0.1:5000/> — головна;
- <http://127.0.0.1:5000/catalog> — каталог;
- <http://127.0.0.1:5000/health> — статус застосунку;
- <http://127.0.0.1:5000/apidocs/> — Swagger UI.

**Зауваження:** наведений `SECRET_KEY` генерується заново для поточної сесії PowerShell. Для повторних локальних запусків збережіть **свій** ключ у приватному сховищі й використовуйте його повторно; інакше старі сесії припинять працювати.

Створити адміністратора можна в **іншому** PowerShell з тими самими `DATABASE` і `SECRET_KEY`, зупинивши або залишивши Flask за потреби:

```powershell
$env:DATABASE = Join-Path (Get-Location) 'data/dev.sqlite'
$env:SECRET_KEY = '<ваш-стабільний-приватний-ключ>'
.\.venv\Scripts\python.exe -m flask --app app create-admin
```

Команда інтерактивно запитує ім'я, email і пароль від 12 до 128 символів. Створюйте адміністратора один раз для конкретної бази. Не зберігайте пароль у коді або історії термінала.

> Для локальної розробки допустима `SESSION_COOKIE_SECURE=0` через HTTP. Для production HTTPS необхідна `SESSION_COOKIE_SECURE=1`.

## 4. Запуск без Docker: Linux / macOS

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
export DATABASE="$PWD/data/dev.sqlite"
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export FLASK_DEBUG=0
export SESSION_COOKIE_SECURE=0
python -m flask --app app run --host 127.0.0.1 --port 5000
```

Якщо у вашій системі інша назва виконуваного Python, змініть лише команду створення середовища. Для створення адміністратора відкрийте ще одну консоль, активуйте `.venv`, задайте той самий шлях `DATABASE` та виконайте `python -m flask --app app create-admin`.

## 5. Запуск у Docker Compose

**Основна конфігурація:** `compose.yaml` — `nginx` + `web` + том SQLite.

У Linux/macOS:

```bash
cp .env.example .env
```

У Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Відредагуйте `.env`: замініть `SECRET_KEY=replace-with-a-long-random-secret` на власне надійне випадкове значення. Не комітьте `.env`.

```bash
docker compose up -d --build --wait
docker compose ps
docker compose logs --tail 60 web nginx
```

Перевірки:

- <http://localhost:8080/>
- <http://localhost:8080/health>
- <http://localhost:8080/api/v1/products>

У типовому `compose.yaml` Nginx відкрито на порту `8080` (через змінну `HTTP_PORT`), а Gunicorn — лише всередині контейнерної мережі на `5000`.

Створення адміністратора:

```bash
docker compose exec web python -m flask --app app create-admin
```

Зупинити без видалення бази:

```bash
docker compose down
```

> **Не використовуйте `docker compose down -v`**, якщо потрібно зберегти дані: ключ `-v` видаляє іменовані томи, зокрема SQLite.

### Docker для розробки

`compose.dev.yaml` запускає Flask напряму на порту `5000`, монтує вихідні файли в контейнер і використовує **окремий** том `sqlite_data_dev`.

```bash
docker compose -f compose.dev.yaml up --build
```

Цю конфігурацію використовуйте тільки локально: вона задає `FLASK_DEBUG=1`.

## 6. Структура коду та правила змін

| Каталог / файл | Що змінювати |
|---|---|
| `app.py` | Глобальна конфігурація, реєстрація маршрутів, health check |
| `routes/shop.py` | Каталог, кошик, оренда, оформлення |
| `routes/auth.py` | Акаунти, ролі, CSRF, реєстрація та вхід |
| `routes/admin.py` | Адмінпанель, промокоди, клієнти, статути замовлень |
| `routes/api_products.py` | JSON API товарів |
| `routes/api_orders.py` | JSON API замовлень |
| `routes/api_common.py` | Єдиний формат JSON v1/v2 |
| `models.py` | SQL, перевірки й транзакції |
| `shop_options.py` | Доставка, оплата, тарифи оренди й захист |
| `templates/` | Jinja2-шаблони HTML |
| `static/css/`, `static/js/` | Візуальний стиль та інтерактивність |
| `tests/` | Автоматизовані перевірки |
| `docs/` | Документація API, архітектури, розгортання, користувача |

Рекомендований порядок зміни функції:

1. Визначте відповідний Blueprint і SQL-методи.
2. Додайте серверну валідацію та перевірку прав.
3. Оновіть HTML, CSS чи JavaScript, якщо змінюється інтерфейс.
4. Додайте тест для успішного та помилкового сценаріїв.
5. Перевірте сумісність `v1`/`v2`, якщо зачеплено API.
6. Оновіть документацію, скриншоти й перевірте Git diff.

Не зберігайте бізнес-правила лише у JavaScript: клієнтську перевірку можна обійти.

## 7. Тестування

Установіть залежності для розробки та виконайте:

```bash
python -m pytest -q
python -m pytest -q --cov=app --cov=models --cov=routes --cov=shop_options --cov-report=term-missing
python -m pytest -v tests/test_admin.py
```

Тести використовують окремі тимчасові SQLite-бази через фікстури `tests/conftest.py`. Не підставляйте реальну production-базу для тестування.

GitHub Actions запускатиме `pytest` після `push` або `pull_request` на Python 3.13. Результати останніх виконань перевіряйте у вкладці [Actions](https://github.com/The-Avangard/Lab-09/actions), а не за історичними цифрами в документації.

**Перед демонстрацією:** перевірте вручну головну, каталог, картку товару, оформлення, реєстрацію, оренду, адмінпанель і адаптивність.

## 8. Робота з API та Swagger

- Swagger UI: `/apidocs/`.
- JSON-специфікація: `/apispec_1.json`.
- Публічні запити: `GET /api/v1/products`, `GET /api/v2/products`, створення замовлення.
- Захищені: керування товарами, перегляд усіх замовлень, зміна статусу.
- Для адміністративних змін потрібні cookie сесії та `X-CSRF-Token` з `/account/csrf`.

Деталі форматів і приклади в [docs/api.md](api.md). Не проводьте змінювальні тестові запити до публічного сайту.

## 9. Розгортання на PythonAnywhere

Публічна адреса: <https://skydreammer.pythonanywhere.com/>.

Це **WSGI-розгортання без Docker**:

- Каталог: `/home/SkyDreammer/Lab-09`.
- Virtualenv: `/home/SkyDreammer/.virtualenvs/avangard`.
- SQLite: `/home/SkyDreammer/avangard-data/database.db`.
- Ключ: приватний файл за межами репозиторію.
- `FLASK_DEBUG=0`, `SESSION_COOKIE_SECURE=1`.
- Статичний маршрут `/static/` налаштовано через PythonAnywhere Web.

### Оновлення з GitHub

Відкрийте Bash на PythonAnywhere:

```bash
workon avangard
cd ~/Lab-09
git status --short
git pull --ff-only origin main
pip install -r requirements.txt
```

Якщо `git status` показує локальні зміни, спочатку розберіться з ними; не перезаписуйте їх автоматично.

Після оновлення натисніть **Reload** у вкладці Web PythonAnywhere. Потім перевірте `/health`, головну сторінку, зображення й базові дії. **Коміти GitHub самі не оновлюють запущену копію сайту.**

Повна інструкція, WSGI, доступ адміністратора та несправності: [docs/deploy.md](deploy.md).

## 10. Резервне копіювання SQLite

База містить акаунти, замовлення, оренди й інші дані; зберігайте резервні копії в приватному місці.

### PythonAnywhere / Linux

```bash
workon avangard
cd ~/Lab-09
export DATABASE="$HOME/avangard-data/database.db"
python scripts/manage_database.py backup
```

Скрипт `scripts/manage_database.py` створює консистентну копію через SQLite Backup API і перевіряє цілісність. Шлях до копії виводиться в консолі; за замовчуванням вона створюється у підкаталозі `backups` біля бази.

### Docker Compose

```bash
docker compose exec web python scripts/manage_database.py backup
```

Не покладайтеся лише на копії всередині одного сервера — періодично зберігайте резервну копію в окремому захищеному сховищі.

## 11. Відновлення та відкат

1. Організуйте вікно обслуговування та **зупиніть записи в базу** (для повного відновлення SQLite найкраще зупинити застосунок).
2. Збережіть поточну ревізію через `git rev-parse HEAD` та створіть актуальний backup.
3. Перевірте шлях до потрібної копії; використовуйте `scripts/manage_database.py restore <шлях-до-копії>` лише в потрібному середовищі зі встановленою змінною `DATABASE`.
4. Якщо необхідно, поверніть сумісний код на попередню ревізію.
5. Перезапустіть застосунок та перевірте `/health`, історію покупок і контрольні записи.

Приклад для **вимкненого** Docker-сервісу `web`:

```bash
docker compose stop web
docker compose run --rm --no-deps web python scripts/manage_database.py restore /app/data/backups/ІМЯ_КОПІЇ.sqlite3
docker compose up -d --wait
```

Скрипт створює резервну копію попереднього стану перед відновленням, якщо поточна база існує. Не виконуйте відкат без перевірки сумісності схеми та резервних копій.

## 12. Типові проблеми

| Проблема | Причина та дії |
|---|---|
| `Could not import 'app'` | Ви не в каталозі `Lab-09`, не активовано venv або відсутні залежності. Перевірте `pwd`, `python --version`, `pip install -r requirements.txt`. |
| `No such command 'create-admin'` | Команда Flask запущена не з того проєкту. Перейдіть до кореня та використовуйте `python -m flask --app app create-admin`. |
| Адмін створено, але вхід не працює | Перевірте шлях `DATABASE` у WSGI та CLI, email і пароль. Однакові налаштування мають використовувати ту саму базу. |
| Помилка `UnicodeDecodeError` у Bash | Спробуйте передати латинські `--name` і `--email` параметрами; не передавайте пароль як аргумент командного рядка. |
| `403` для адміністративного API | Потрібна сесія адміністратора та правильний `X-CSRF-Token`. |
| Не видно змін на PythonAnywhere | Після `git pull` виконайте Web → Reload та оновіть браузер. |
| Не відображаються CSS/зображення | Перевірте відображення `/static/` і шлях `Lab-09/static` у Web. |
| `500 Internal Server Error` | Перегляньте error log Flask/WSGI, модулі, env і права SQLite. |
| Зникли сесії | Не змінюйте постійний `SECRET_KEY` на кожному запуску. |
| Конфлікт `git pull --ff-only` | Перевірте локальні зміни, гілку та розбіжності; не використовуйте бездумно `git reset --hard`. |

## 13. Безпека та командна робота

- Не публікуйте реальні паролі, `SECRET_KEY`, `.env`, cookie, CSRF-токени й персональні дані клієнтів.
- Розділяйте локальну, тестову та production-бази.
- Не вимикайте CSRF і перевірку прав заради швидкого тестування.
- Проводьте код-рев'ю змін, запускайте тести та використовуйте зрозумілі повідомлення комітів.
- Актуалізуйте [README](../README.md), [архітектуру](architecture.md), [API](api.md) і [посібник користувача](user-guide.md), якщо змінюється поведінка застосунку.

---

**Пов'язані документи:** [README](../README.md) · [Архітектура](architecture.md) · [REST API](api.md) · [Розгортання](deploy.md) · [Тестування](../TESTING.md).