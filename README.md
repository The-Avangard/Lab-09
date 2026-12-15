# AVANGARD SHOP — інтернет-магазин техніки

**Лабораторна робота №9 · Основи програмної інженерії · ІПЗ-22**

[![Flask tests](https://github.com/The-Avangard/Lab-09/actions/workflows/tests.yml/badge.svg)](https://github.com/The-Avangard/Lab-09/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-000000?logo=flask)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

**[Відкрити сайт](https://skydreammer.pythonanywhere.com/)** · [Каталог](https://skydreammer.pythonanywhere.com/catalog) · [Swagger UI](https://skydreammer.pythonanywhere.com/apidocs/) · [Health Check](https://skydreammer.pythonanywhere.com/health) · [GitHub Actions](https://github.com/The-Avangard/Lab-09/actions)

![Головна сторінка AVANGARD SHOP](lab-reports/screenshots/Page-report/main-desktop.png)

| Показник | Результат |
|---|---:|
| Таблиці SQLite (включно зі службовими) | 11 |
| Операції версійного REST API | 18 |
| Успішні автоматизовані тести (CI від 15.12.2026) | 80 |
| Покриття вибраних Python-модулів | 85% |

**AVANGARD SHOP** — навчальний командний інтернет-магазин техніки, створений у межах дисципліни «Основи програмної інженерії». Проєкт допомагає покупцеві підібрати, придбати або орендувати техніку, а адміністратору — керувати каталогом, замовленнями та заявками.

Мета лабораторної №9 — завершити розробку застосунку, розширити функціонал, усунути виявлені недоліки, підготувати документацію, розгорнути сайт і продемонструвати результат.

## Зміст

- [Публічне розгортання](#публічне-розгортання)
- [Команда та внесок учасників](#команда-та-внесок-учасників)
- [Contributors](#contributors)
- [AI-асистенти](#ai-асистенти)
- [Основний функціонал](#основний-функціонал)
- [Нові та вдосконалені функції ЛР №9](#нові-та-вдосконалені-функції-лр-9)
- [Технологічний стек](#технологічний-стек-та-обґрунтування-вибору)
- [Архітектура](#архітектура)
- [База даних](#база-даних)
- [REST API](#rest-api)
- [Сторінки та взаємодія клієнта із сервером](#сторінки-та-взаємодія-клієнта-із-сервером)
- [Локальний запуск без Docker](#локальний-запуск-без-docker)
- [Запуск через Docker](#запуск-через-docker)
- [Розгортання та оновлення на PythonAnywhere](#розгортання-та-оновлення-на-pythonanywhere)
- [Акаунти та створення адміністратора](#акаунти-та-створення-адміністратора)
- [Виправлені помилки та технічні рішення](#виправлені-помилки-та-технічні-рішення)
- [Покращення UI та UX](#покращення-ui-та-ux)
- [Безпека](#безпека)
- [Тестування та CI](#тестування-та-ci)
- [Сценарій демонстрації](#сценарій-демонстрації)
- [Документація](#документація)
- [Відомі обмеження та подальший розвиток](#відомі-обмеження-та-подальший-розвиток)
- [Висновки](#висновки)
- [Авторство та ліцензія](#авторство-та-ліцензія)

## Публічне розгортання

| Ресурс | Посилання |
|---|---|
| Сайт | [AVANGARD SHOP](https://skydreammer.pythonanywhere.com/) |
| Каталог | [Каталог товарів](https://skydreammer.pythonanywhere.com/catalog) |
| Перевірка стану | [Health Check](https://skydreammer.pythonanywhere.com/health) |
| API товарів v1 | [GET /api/v1/products](https://skydreammer.pythonanywhere.com/api/v1/products) |
| Swagger UI | [Документація API](https://skydreammer.pythonanywhere.com/apidocs/) |
| Репозиторій | [The-Avangard/Lab-09](https://github.com/The-Avangard/Lab-09) |

Застосунок розгорнуто 15.12.2026 на PythonAnywhere через WSGI (Python 3.13.1, Flask 3.1.3). HTTPS увімкнено, статичні файли підключено, база SQLite зберігається поза каталогом Git. Під час початкової перевірки головна сторінка відобразилася, а `/health` повернув:

```json
{"database":"connected","status":"healthy"}
```

Це підтверджує доступність застосунку та підключення до бази, але не замінює перевірку всіх користувацьких сценаріїв. На безкоштовному тарифі PythonAnywhere потрібно періодично продовжувати роботу сайту в панелі Web. На хостингу використовується WSGI, а Docker Compose залишається окремим способом локального або серверного розгортання.

## Команда та внесок учасників

Група ІПЗ-22. Ролі взято з репозиторію, напрями — зі звітів та історії комітів. Спільні зміни не приписуються лише одному учаснику.

| Учасник | Роль | GitHub | Основні напрями | Індивідуальний звіт |
|---|---|---|---|---|
| Шульга Андрій Сергійович | Teamlead | [@shulgaaa294-stack](https://github.com/shulgaaa294-stack) | Каталог, моделі й фільтрація, картка товару, динамічний кошик, оренда, архітектура і посібник розробника | [Звіт](lab-reports/lab-09-report-andrii.md) |
| Грицюк Назар Олександрович | Developer | [@SkyDreammer-exe](https://github.com/SkyDreammer-exe) | Авторизація, профіль, історія покупок та оренди, доставка й оплата, інтерфейс кошика, галерея, посібник користувача, публічне розгортання | [Звіт](lab-reports/lab-09-report-nazar.md) |
| Смоляр Орест Миколайович | QA | [@Mphizard](https://github.com/Mphizard) | Підбір ноутбуків, адмінпанель, API, Postman, тестове середовище, автоматизовані перевірки та CI | [Звіт](lab-reports/lab-09-report-orest.md) |

### Підтвердження внеску в ЛР №9

| Учасник | Вибрані зміни (посилання на коміти) |
|---|---|
| Андрій | [Динамічний кошик](https://github.com/The-Avangard/Lab-09/commit/8406e06), [інтерактивні дати оренди](https://github.com/The-Avangard/Lab-09/commit/36b4581), [тести оренди](https://github.com/The-Avangard/Lab-09/commit/5f130c0), [архітектура](https://github.com/The-Avangard/Lab-09/commit/8e975e1) |
| Назар | [Авторизація та кабінет](https://github.com/The-Avangard/Lab-09/commit/01400a2), [історія покупок](https://github.com/The-Avangard/Lab-09/commit/b8dbe7b), [доставка та оплата](https://github.com/The-Avangard/Lab-09/commit/540eb22), [посібник користувача](https://github.com/The-Avangard/Lab-09/commit/ed565cf) |
| Орест | [Підбір ноутбуків](https://github.com/The-Avangard/Lab-09/commit/ccc4f23), [перевірки доступу API](https://github.com/The-Avangard/Lab-09/commit/7c573cd), [виправлення промокодів](https://github.com/The-Avangard/Lab-09/commit/f122e8b), [GitHub Actions](https://github.com/The-Avangard/Lab-09/commit/22ba9ab) |

Фінальний спільний коміт [8dca164](https://github.com/The-Avangard/Lab-09/commit/8dca16428aa2ab263d7d342f5147e4394c550087) містить додаткові функції, виправлення й тести; у ньому зазначено співавторів. Наведені приклади не є повним обліком внеску. Див. [історію комітів](https://github.com/The-Avangard/Lab-09/commits/main/).

## Contributors

[Переглянути статистику внеску учасників на GitHub](https://github.com/The-Avangard/Lab-09/graphs/contributors) · [Історія комітів](https://github.com/The-Avangard/Lab-09/commits/main/)

| [@shulgaaa294-stack](https://github.com/shulgaaa294-stack) | [@SkyDreammer-exe](https://github.com/SkyDreammer-exe) | [@Mphizard](https://github.com/Mphizard) |
|:---:|:---:|:---:|
| Teamlead | Developer | QA |

## AI-асистенти

- **[ChatGPT](https://chatgpt.com/)** — технічні консультації, аудит і документація.
- **[OpenAI Codex](https://openai.com/codex/)** — допомога з розробкою та налагодженням коду.

Відповідальність за перевірку, інтеграцію та пояснення реалізованих рішень належить учасникам команди.

## Основний функціонал

- Каталог техніки з пошуком, фільтрацією та картками товарів.
- Інтерактивний підбір ноутбуків за призначенням, перегляд характеристик і галереї.
- Додавання товарів до кошика, зміна кількості та обчислення вартості.
- Реєстрація, авторизація, профіль, історія покупок і заявки на оренду.
- Оформлення замовлення гостем або авторизованим користувачем; вибір доставки, оплати й додаткових послуг.
- Оренда техніки з перевіркою доступності дат.
- Адмінпанель для керування товарами, клієнтами, замовленнями, повідомленнями зворотного зв’язку, заявками та промокодами.
- REST API версій v1 і v2, інтерактивна документація Swagger та колекція Postman.

## Нові та вдосконалені функції ЛР №9

| Функція | Реалізація | Користь |
|---|---|---|
| Інтерактивний підбір ноутбуків | `routes/shop.py`, головна сторінка | Допомагає вибрати модель для навчання, роботи або ігор з актуального каталогу. |
| Динамічний кошик | `routes/shop.py`, `static/js/cart.js` | Оновлення кількості й суми без повного перезавантаження сторінки. |
| Доставка й оплата | `shop_options.py`, `templates/cart.html` | Вибір способу отримання товару та оплати. |
| Оренда техніки | `routes/shop.py`, `models.py`, адмінпанель | Заявки на визначений період, перевірка перетину дат та підтвердження адміністратором. |
| Схожі товари | `models.py`, `templates/product_detail.html` | Пропозиції інших товарів відповідної категорії. |
| Нещодавно переглянуті товари | `routes/shop.py`, `templates/product_detail.html` | Швидке повернення до переглянутих позицій; історію можна очистити. |
| Попередній розрахунок промокоду | `POST /cart/promo` | Перевірка знижки та підсумкової вартості до створення замовлення. |
| Повторне замовлення | `POST /account/orders/<order_id>/repeat` | Відновлення позицій власного замовлення в кошику з актуальними цінами. |

Серверну логіку функцій перевіряють автоматизовані тести; сценарії останніх доповнень містить `tests/test_lab09_features.py`. Повний перелік змін доступний в [історії комітів](https://github.com/The-Avangard/Lab-09/commits/main/).

### Особливості реалізації нових функцій

**Підбір ноутбуків.** Рекомендації формуються на основі каталогу; ціни беруться з бази даних, а за відсутності рекомендованої моделі застосунок може запропонувати альтернативу. Перевірки містяться в `tests/test_home_picker.py`.

**Оренда.** Заявка містить товар, період, контактні дані, добову ставку та загальну вартість. Підтвердження виконує адміністратор. Для підтверджених заявок сервер перевіряє перетин періодів; дата повернення може бути датою початку наступної оренди. Стани: `pending`, `confirmed`, `declined`, `cancelled`.

**Кошик і промокод.** Склад кошика зберігається у сесії. Попередній розрахунок промокоду перевіряє актуальні ціни, доступність товарів і кількість. `POST /cart/promo` не створює замовлення та не змінює склад кошика. Вартість повторно визначається на сервері під час оформлення.

**Схожі та переглянуті товари.** Для рекомендацій відбираються до трьох доступних товарів тієї самої категорії з найменшою різницею цін. Історія зберігає до п'яти ID у сесії. Із нещодавно переглянутих виключаються недоступні товари та позиції, уже показані серед аналогів. Історію можна очистити.

**Повторення покупки.** Сервер перевіряє належність замовлення поточному користувачу. Доступні товари додаються до наявного кошика, недоступні позиції пропускаються. Використовуються актуальні ціни, а не історична вартість замовлення. Промокод і додаткові послуги покупець перевіряє повторно.

## Технологічний стек та обґрунтування вибору

| Компонент | Технологія | Чому обрано |
|---|---|---|
| Backend | Python, Flask | Невеликий вебфреймворк із підтримкою маршрутів, сесій і Blueprint; відповідає масштабу навчального проєкту. |
| Frontend | HTML, CSS, JavaScript, Jinja2 | Серверні HTML-шаблони та інтерактивність без окремої системи збирання SPA. |
| База даних | SQLite | Просте розгортання без окремого сервера бази; підходить для навчального магазину. |
| API | REST, JSON, Flasgger | Відокремлення програмного доступу до товарів і замовлень та інтерактивна документація. |
| Локальне розгортання | Docker, Docker Compose, Gunicorn, Nginx | Відтворюване середовище, HTTP-проксі та окремий том для даних. |
| Публічний хостинг | PythonAnywhere, WSGI | Розгортання Flask із постійним файлом SQLite без необхідності запускати Docker на хостингу. |
| Тестування | pytest, pytest-cov, Postman | Автоматизована перевірка поведінки коду й ручна перевірка API. |
| Контроль версій і CI | Git, GitHub, GitHub Actions | Історія змін і автоматичний запуск тестів після push та pull request. |

## Архітектура

```mermaid
flowchart LR
    U[Браузер] -->|HTTPS| W[PythonAnywhere WSGI]
    W --> F[Flask]
    W --> S[Статичні файли]
    F --> R[Blueprints]
    R --> T[Jinja2 HTML]
    R --> J[REST JSON API]
    R --> M[models.py]
    M --> D[(SQLite)]
```

У локальній Docker-конфігурації Nginx приймає HTTP-запити, віддає статичні ресурси й передає динамічні запити Gunicorn/Flask. SQLite зберігається в іменованому томі `sqlite_data`. На PythonAnywhere функцію запуску Flask виконує WSGI, а база зберігається в окремому каталозі облікового запису.

### Потік оформлення покупки

```mermaid
sequenceDiagram
    actor U as Покупець
    participant B as Браузер
    participant F as Flask
    participant M as models.py
    participant D as SQLite
    U->>B: Підтвердження кошика
    B->>F: POST /checkout
    F->>F: CSRF та валідація полів
    F->>M: Перевірка товарів, цін і знижки
    M->>D: Читання актуальних даних
    D-->>M: Товари та промокод
    alt Дані коректні
        M->>D: Збереження замовлення і позицій
        D-->>M: Ідентифікатор замовлення
        M-->>F: Результат
        F-->>B: Перехід до підтвердження
    else Дані некоректні
        M-->>F: Помилка перевірки
        F-->>B: Форма з повідомленням
    end
```

Схема спрощено відображає відповідальність компонентів, а не дослівний порядок усіх SQL-операцій.

### Структура репозиторію

```text
Lab-09/
├── app.py                  # Конфігурація Flask, реєстрація маршрутів, health check
├── models.py               # SQLite, таблиці, SQL-запити та операції з даними
├── shop_options.py         # Доставка, оплата, оренда, додаткові послуги
├── routes/                 # Blueprint: магазин, акаунти, адмінпанель, REST API
├── templates/              # HTML/Jinja2-шаблони
├── static/                 # CSS, JavaScript та зображення
├── tests/                  # Автоматизовані тести
├── postman/                # Колекція API-запитів
├── docs/                   # Технічна і користувацька документація
├── lab-reports/            # Індивідуальні звіти та скриншоти
├── scripts/                # Допоміжні скрипти для бази даних
├── .github/workflows/      # GitHub Actions
├── Dockerfile
├── compose.yaml
├── compose.dev.yaml
├── nginx.conf
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── TESTING.md
```

Докладніше: [архітектура та потоки даних](docs/architecture.md).

## База даних

SQLite містить 11 прикладних і службових таблиць, оголошених у `models.py`. Схема нижче відображає реальні зовнішні ключі, а не умовну модель магазину.

```mermaid
erDiagram
    accounts |o--o{ orders : account_id
    accounts ||--o| account_settings : account_id
    accounts |o--o{ rental_requests : account_id
    clients |o--o{ orders : client_id
    clients |o--o{ feedback : client_id
    products ||--o| product_showcase : product_id
    products ||--o{ order_items : product_id
    products |o--o{ rental_requests : product_id
    orders ||--o{ order_items : order_id
    orders ||--o{ order_status_events : order_id
    accounts {
        int id PK
        text name
        text email UK
        text password_hash
        text role
        text created_at
    }
    account_settings {
        int account_id PK, FK
        text phone
        text delivery_method
        text delivery_city
        text delivery_address
    }
    clients {
        int id PK
        text name
        text email UK
        text phone
        text created_at
    }
    feedback {
        int id PK
        int client_id FK
        text name
        text email
        text message
        text created_at
    }
    products {
        int id PK
        text name
        text category
        text description
        text specifications
        real price
        text image_url
        int is_available
        text created_at
    }
    product_showcase {
        int product_id PK, FK
        text seed_name UK
        text image_urls
        text source_url
        text spec_scope
    }
    orders {
        int id PK
        int client_id FK
        int account_id FK
        text customer_name
        text email
        text phone
        text address
        text checkout_details
        real total_price
        text promo_code
        real discount_amount
        text status
        text created_at
    }
    order_items {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        real unit_price
        text protection
    }
    rental_requests {
        int id PK
        int product_id FK
        int account_id FK
        text product_name
        text customer_name
        text phone
        text pickup_date
        text return_date
        int daily_rate
        int total_price
        text status
        text created_at
    }
    order_status_events {
        int id PK
        int order_id FK
        text status
        text created_at
    }
    promo_codes {
        int id PK
        text code UK
        real discount_percent
        int is_active
        text created_at
    }
    app_migrations {
        text version PK
        text applied_at
    }
```

| Таблиця | Призначення |
|---|---|
| `accounts`, `account_settings` | Облікові записи, хеші паролів, ролі та налаштування доставки |
| `clients` | Контактні записи клієнтів |
| `products`, `product_showcase` | Каталог, характеристики, доступність і додаткові зображення |
| `orders`, `order_items` | Замовлення, склад покупки та ціни на момент оформлення |
| `order_status_events` | Історія статусів замовлення |
| `rental_requests` | Період, ставка, вартість і статус оренди |
| `promo_codes` | Код знижки, відсоток і ознака активності |
| `feedback` | Повідомлення зворотного зв’язку |
| `app_migrations` | Облік застосованих змін структури та даних |

### Цілісність і технічні рішення

- `order_items` реалізує зв'язок багато-до-багатьох між замовленнями й товарами. `unit_price` зберігає історичну ціну.
- `orders.promo_code` — текстове значення, а не зовнішній ключ: у ER-діаграмі зв'язок з `promo_codes` навмисно не позначено.
- Відсутній `account_id` дозволяє гостьові замовлення; видалення акаунта не каскадує видалення історичних замовлень. Залежні налаштування акаунта видаляються каскадно.
- Видалення товару, на який посилається позиція замовлення, обмежене `ON DELETE RESTRICT`. Дочірні позиції та історія статусів видаляються при видаленні замовлення.
- `PRAGMA foreign_keys = ON` виконується для підключення SQLite. Застосовано `CHECK`, `UNIQUE` та індекси, зокрема для категорій, історії статусів і періодів оренди.
- Тригери `order_status_on_create` та `order_status_on_change` записують історію станів у `order_status_events`.
- Схожі товари: до трьох доступних позицій тієї самої категорії з найменшою різницею цін. Історія переглядів: до п'яти ID у сесії.
- Оренда: періоди перетинаються за умов `existing_start < requested_end` та `existing_end > requested_start`. Перевірка підтверджених заявок виконується з транзакцією; створення заявки та підтвердження — окремі операції.

Джерело схеми: [`models.py`](models.py). SQLite використовує один файл; за підвищеного конкурентного навантаження доцільно виміряти затримки й оцінити серверну СУБД.

## REST API

18 операцій для товарів та замовлень: дев'ять у кожній версії. Маршрути реалізовано у `routes/api_products.py`, `routes/api_orders.py`; спільний формат відповідей — у `routes/api_common.py`. Swagger UI — `/apidocs/`, JSON-опис — `/apispec_1.json`.

### Ендпоінти

| Метод | Маршрут (v1 або v2) | Доступ | Успіх | Основні помилки |
|---|---|---|---|---|
| GET | `/api/{version}/products` | Публічний | 200 | 400 |
| GET | `/api/{version}/products/{product_id}` | Публічний | 200 | 404 |
| POST | `/api/{version}/products` | Адмін + CSRF | 201 | 400, 401, 403 |
| PUT | `/api/{version}/products/{product_id}` | Адмін + CSRF | 200 | 400, 401, 403, 404 |
| DELETE | `/api/{version}/products/{product_id}` | Адмін + CSRF | 200 | 401, 403, 404, 409 |
| GET | `/api/{version}/orders` | Адмін | 200 | 400, 401, 403 |
| GET | `/api/{version}/orders/{order_id}` | Адмін | 200 | 401, 403, 404 |
| POST | `/api/{version}/orders` | Публічний | 201 | 400, 409 |
| PATCH | `/api/{version}/orders/{order_id}` | Адмін + CSRF | 200 | 400, 401, 403, 404 |

`version` = `v1` або `v2`. Таблиця не враховує службові та HTML-маршрути. Пошук товарів приймає параметри `q` і `category`, список замовлень — `status`. Невідома категорія або статус відхиляються.

### Версії API

GET `/api/v1/products/1` повертає об'єкт товару без зовнішньої обгортки. Наведені нижче значення — приклад формату, а не результати фактичного запиту до публічної бази.

```json
{
  "id": 1,
  "category": "Ноутбук",
  "name": "Ігровий ноутбук",
  "description": "Ноутбук для ігор і роботи.",
  "specifications": "32 ГБ RAM, SSD 1 ТБ",
  "price": 54999.0,
  "image_url": "https://example.com/laptop.jpg",
  "is_available": true,
  "created_at": "2026-11-16 12:00:00"
}
```

GET `/api/v2/products/1` повертає ті самі поля всередині `data` та додає `version`. Скорочений приклад:

```json
{"version":"v2","data":{"id":1,"name":"Ігровий ноутбук","price":54999.0}}
```

Для списків у v1 — JSON-масив, у v2 — масив у `data`. Для помилок відрізняється форма відповіді. Наприклад, 404:

```json
{"error":"Товар не знайдено."}
```

```json
{"version":"v2","error":{"message":"Товар не знайдено."}}
```

Для помилок валідації може бути додане поле `details` (у v2 — всередині `error`). Видалення товару в v1 повертає `message`, а v2 — `version`, `data.deleted` і `message`.

### Приклади запитів

Публічна перевірка каталогу (без зміни даних):

```bash
curl 'https://skydreammer.pythonanywhere.com/api/v1/products?q=Asus'
curl 'https://skydreammer.pythonanywhere.com/api/v2/products/1'
```

Для створення/повної заміни товару (POST або PUT) передають JSON. Приклад для локального тестового середовища:

```json
{"category":"Ноутбук","name":"Тестовий ноутбук","price":30000,"description":"Демо","specifications":"16 ГБ RAM","image_url":""}
```

Обов'язкові поля — `category`, `name`, `price`; ціна має бути скінченним невід'ємним числом, категорія — з переліку `PRODUCT_CATEGORIES`.

POST `/api/v1/orders` або `/api/v2/orders` приймає, наприклад:

```json
{
  "customer_name":"Демо Покупець",
  "email":"buyer@example.test",
  "address":"Тестова адреса",
  "items":[{"product_id":1,"quantity":1}]
}
```

Потрібно вказати email або телефон. Не більше 50 позицій, кількість одиниць одного товару 1–99; ціни й сума визначаються сервером. Успішна відповідь — 201 із деталями замовлення та позиціями (`items`), у v2 — всередині `data`. Не надсилайте демонстраційні записи у чужу робочу базу.

PATCH `/api/v1/orders/{order_id}` або відповідний v2 приймає `{"status":"В обробці"}`. Допустимі стани: «Нове», «В обробці», «Відправлено», «Доставлено», «Скасовано». Успішна відповідь — 200 із оновленим замовленням. Невідомий статус — 400; відсутнє замовлення — 404.

### Вхід і права доступу

<a id="адміністративні-запити-api"></a>

Для адміністративних операцій потрібна cookie активної сесії адміністратора, а для зміни даних — заголовок `X-CSRF-Token`. Токен отримують через `GET /account/csrf` після входу. У Postman спочатку отримують форму `GET /account/login`, потім передають `email`, `password`, `csrf_token` через POST у форматі `application/x-www-form-urlencoded` зі збереженою cookie. У Swagger необхідна та сама сесія браузера. У вихідному `app.py` Swagger описує схему `http`; для HTTPS-хостингу варто перевірити інтерактивні запити й узгодити конфігурацію з фактичною схемою.

Докладні специфікації кожного endpoint-а, схеми та приклади відповідей є у [Swagger UI](https://skydreammer.pythonanywhere.com/apidocs/), [коді API](routes/) та [колекції Postman](postman/Lab-05.postman_collection.json). Для перевірки фактичного публічного API використовуйте GET-запити.

## Сторінки та взаємодія клієнта із сервером

| URL | Призначення |
|---|---|
| `/`, `/categories`, `/catalog` | Головна, категорії й каталог |
| `/catalog/{product_id}` | Картка товару, характеристики, галерея, рекомендації |
| `/rentals`, `/rentals/{product_id}` | Вибір техніки й оформлення оренди |
| `/cart`, `/checkout/complete` | Кошик та підтвердження покупки |
| `/account/register`, `/account/login`, `/account` | Реєстрація, вхід, кабінет |
| `/account/orders`, `/account/orders/{order_id}`, `/account/rentals` | Історія покупок, деталі й оренди |
| `/about`, `/contacts`, `/feedback` | Інформація та зворотний зв'язок |
| `/admin/`, `/admin/products`, `/admin/clients`, `/admin/promos`, `/admin/rentals` | Керування магазином (адміністратор) |
| `/api-demo`, `/apidocs/`, `/health` | Демонстрація API, Swagger, стан сервера |

Сайт використовує серверне формування HTML (Jinja2), а не SPA: Flask обробляє URL та передає дані до шаблону. Окремі інтерактивні дії кошика і перевірки промокоду виконуються запитами JavaScript; публічний REST API надає JSON незалежно від HTML-сторінок.

## Локальний запуск без Docker

Для Windows PowerShell потрібні Git та Python 3.13. У новому каталозі:

```powershell
git clone https://github.com/The-Avangard/Lab-09.git
cd Lab-09
py -3.13 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
$env:DATABASE = Join-Path $PWD 'data/dev.sqlite'
$env:SECRET_KEY = & ./.venv/Scripts/python.exe -c "import secrets; print(secrets.token_hex(32))"
$env:FLASK_DEBUG = '0'
$env:SESSION_COOKIE_SECURE = '0'
./.venv/Scripts/python.exe app.py
```

Відкрити `http://127.0.0.1:5000/` та `http://127.0.0.1:5000/health`. База ініціалізується при імпорті застосунку. Змінні оточення діють у поточній сесії; для наступних запусків збережіть той самий секрет у приватному середовищі, щоб не завершувати попередні сесії. Для створення адміністратора після налаштування змінних і до запуску сервера використайте `./.venv/Scripts/python.exe -m flask --app app create-admin`.

## Запуск через Docker

Потрібні Git та Docker з Docker Compose. Клонуйте репозиторій:

```bash
git clone https://github.com/The-Avangard/Lab-09.git
cd Lab-09
```

Створіть локальний `.env` зі зразка (PowerShell):

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

У Linux/macOS можна використати `cp -n .env.example .env`. Установіть власний випадковий `SECRET_KEY` у `.env`. Не публікуйте цей файл. Для локального HTTP залиште `SESSION_COOKIE_SECURE=0`.

```bash
docker compose up -d --build --wait
docker compose ps
```

| Сторінка | Адреса |
|---|---|
| Головна | http://localhost:8080/ |
| Каталог | http://localhost:8080/catalog |
| Кошик | http://localhost:8080/cart |
| Адмінпанель | http://localhost:8080/admin/ |
| Health Check | http://localhost:8080/health |
| Swagger UI | http://localhost:8080/apidocs/ |

Для зупинки зі збереженням бази:

```bash
docker compose down
```

Не використовуйте `-v`, якщо необхідно зберегти дані. Докладні інструкції локального запуску, резервування та відкату: [посібник розробника](docs/developer-guide.md).

### Контейнери, томи й обґрунтування

| Компонент | Конфігурація |
|---|---|
| `web` | Багатоетапний Dockerfile, `python:3.13-slim`, Gunicorn з одним worker, внутрішній порт 5000, непривілейований користувач `app` |
| `nginx` | `nginx:alpine`, зовнішній порт `${HTTP_PORT:-8080}`, reverse proxy до `web`, статичні файли |
| `sqlite_data` | Іменований том у `/app/data`, зберігає SQLite між звичайними перезапусками контейнерів |
| Health check | HTTP-запит до `/health`; Nginx залежить від готовності `web` |
| Журнали | Docker `json-file`, обмеження 10 MB на файл, максимум 3 файли для кожного сервісу |

Багатоетапна збірка відокремлює встановлення залежностей від runtime. Один worker спрощує роботу з SQLite; рішення щодо паралельності потрібно переглядати після вимірювань навантаження. Резервні копії та відкат: [developer-guide.md](docs/developer-guide.md).

## Розгортання та оновлення на PythonAnywhere

Публічне розгортання виконано через Python 3.13, віртуальне середовище `avangard`, WSGI і статичний маршрут `/static/`. Це окремий спосіб запуску від локального Docker Compose.

```mermaid
flowchart TB
  subgraph local[Docker Compose]
    N[Nginx] --> G[Gunicorn + Flask]
    G --> V[(sqlite_data)]
  end
  subgraph hosting[PythonAnywhere]
    H[HTTPS] --> W[WSGI + Flask]
    W --> P[(SQLite поза Git)]
  end
```

### Змінні середовища

| Змінна | Призначення | Локально | Публічний хостинг |
|---|---|---|---|
| `SECRET_KEY` | Підпис сесій | Випадкове приватне значення | Постійне приватне значення поза репозиторієм |
| `DATABASE` | Шлях до SQLite | `data/dev.sqlite` або `/app/data/database.db` у Docker | `~/avangard-data/database.db` (повний шлях у WSGI) |
| `FLASK_DEBUG` | Режим налагодження | `0` за замовчуванням | `0` |
| `SESSION_COOKIE_SECURE` | Передавання cookie лише через HTTPS | `0` для HTTP | `1` |
| `HTTP_PORT` | Публічний порт Nginx у Compose | `8080` за замовчуванням | Не використовується WSGI |
| `PORT` | Порт прямого запуску `app.py` | `5000` за замовчуванням | Не використовується WSGI |

### Відтворення розгортання

1. Клонувати Git-репозиторій у Bash PythonAnywhere, створити `mkvirtualenv --python=/usr/bin/python3.13 avangard` і встановити `pip install -r requirements.txt`.
2. У Web створити застосунок через Manual configuration (Python 3.13); Source code і Working directory — каталог `Lab-09`, Virtualenv — `~/.virtualenvs/avangard` (вказувати абсолютні шляхи).
3. Створити приватний каталог `avangard-data` у домашньому каталозі, постійний секретний ключ та налаштувати WSGI: додати шлях проєкту в `sys.path`, прочитати ключ із приватного файлу, встановити змінні `DATABASE`, `FLASK_DEBUG=0`, `SESSION_COOKIE_SECURE=1`; імпортувати `from app import app as application`.
4. Static files: URL `/static/`, Directory — абсолютний шлях до `Lab-09/static`. Увімкнути Force HTTPS, натиснути Reload та перевірити `/health`.

Оновлення коду після нових комітів (консоль власника сайту):

```bash
cd ~/Lab-09
workon avangard
git status --short
git pull --ff-only origin main
pip install -r requirements.txt
```

Перед оновленням зберегти резервну копію бази через SQLite backup API. Якщо є незбережені локальні зміни або конфлікти, не перезаписувати їх автоматично. Після оновлення натиснути Reload у Web, перевірити `/health`, каталог, статичні ресурси та сценарії покупок. База і ключ знаходяться поза Git, тому звичайне оновлення коду їх не перезаписує. Не публікувати конфігурацію з секретами.

### Типові проблеми

| Симптом | Що перевірити |
|---|---|
| Сторінка помилки після Reload | Error log, версію Python, шлях Virtualenv, імпорт `application` у WSGI |
| Немає CSS або зображень | URL `/static/`, абсолютний шлях, Reload; для зовнішніх зображень — доступність їх джерел |
| Вхід не зберігається | Постійність `SECRET_KEY`, HTTPS, параметри cookie |
| База не підключається | Абсолютний `DATABASE`, існування каталогу, права запису |
| Swagger надсилає HTTP-запит на HTTPS-сайті | Перевірити поле `schemes` у конфігурації Swagger |
| Зміни на GitHub не видно на сайті | `git pull`, залежності, Reload у PythonAnywhere |

## Акаунти та створення адміністратора

Реєстрація доступна через меню «Увійти → Зареєструватися». Покупки авторизованого користувача доступні в розділі «Мої замовлення». Гість також може оформити покупку.

Створення адміністратора (команда запитує ім'я, email та пароль):

```bash
docker compose exec web flask --app app create-admin
```

При локальному запуску Windows у налаштованому середовищі:

```powershell
py -m flask --app app create-admin
```

Використовуйте окрему адресу адміністратора, якої ще немає в базі. Не публікуйте справжні паролі, секретний ключ або дані покупців. Для PythonAnywhere команда має виконуватися в активному віртуальному середовищі з тим самим шляхом `DATABASE`, який зазначено у WSGI.

## Виправлені помилки та технічні рішення

| Проблема або виклик | Рішення | Перевірка |
|---|---|---|
| Імпорт `HTMLParser` у тесті сторінок спричинив помилку CI | Виправлено імпорт у коміті [`7bb80b5`](https://github.com/The-Avangard/Lab-09/commit/7bb80b5) | Наступний запуск GitHub Actions успішний |
| Форма промокодів використовувала неправильну змінну шаблону | Виправлено звернення до `promo` | Тести створення та редагування промокодів |
| Ризик подвійної оренди в однаковий період | Перевірка перетину дат і повторна перевірка при підтвердженні | `tests/test_rentals.py` |
| Некоректні поля відгуків | Серверна валідація та CSRF | `tests/test_lab09_features.py` |
| Ризик змінити кошик неавторизованим стороннім запитом | Перевірка CSRF для операцій кошика | `tests/test_lab09_features.py` |
| Ризик доступу до чужого замовлення | Перевірка власника при повторному замовленні | `tests/test_lab09_features.py` |
| Залежність тестів від робочих даних | Окремі тимчасові SQLite-бази | `tests/conftest.py` |

Для публічного розгортання обрано PythonAnywhere замість Render, щоб уникнути втрати SQLite при перезапуску тимчасової файлової системи безкоштовного Render. SQLite простіша за окремий сервер СУБД, але для значного зростання одночасних записів потрібно оцінити перехід на PostgreSQL.

## Покращення UI та UX

Головна сторінка отримала інтерактивний підбір техніки та оновлені анімації. Оновлено оформлення кошика, картки товару й оформлення покупки. Покупець отримує зворотний зв'язок при зміні кількості товарів, перевірці промокоду та некоректних даних. Наявні скриншоти десктопної і мобільної версій; актуальну адаптивність потрібно додатково перевіряти в браузері.

| Головна сторінка | Каталог |
|---|---|
| ![Головна](lab-reports/screenshots/Page-report/main-desktop.png) | ![Каталог](lab-reports/screenshots/Page-report/catalog-desktop.png) |
| **Сторінка категорій** | **Кошик** |
| ![Категорії](lab-reports/screenshots/Page-report/category-desktop.png) | ![Кошик](lab-reports/screenshots/Page-report/basket-desktop.png) |

### Приклади адаптивного інтерфейсу

| Головна (мобільний екран) | Каталог (мобільний екран) | Кошик (мобільний екран) |
|:---:|:---:|:---:|
| <img src="lab-reports/screenshots/Page-report/main-mobile.png" width="220" alt="Головна на мобільному екрані"> | <img src="lab-reports/screenshots/Page-report/catalog-mobile.png" width="220" alt="Каталог на мобільному екрані"> | <img src="lab-reports/screenshots/Page-report/basket-mobile.png" width="220" alt="Кошик на мобільному екрані"> |

Це наявні знімки з репозиторію. Вони ілюструють мобільне оформлення, але не замінюють повторну перевірку поточної публічної версії.

## Безпека

- Розмежування прав покупця й адміністратора на сервері.
- CSRF-токени для форм та захищених операцій API.
- Серверна валідація введених даних і перевірка власника замовлення.
- Секретний ключ через змінну середовища; `.env` і локальні бази не публікуються.
- HTTPS на PythonAnywhere, `SESSION_COOKIE_SECURE=1`, вимкнений Flask Debug.
- Використання окремої тестової бази замість робочої.

Ці заходи зменшують ризики, але не означають, що проведено повний аудит безпеки.

## Тестування та CI

У корені проєкту в активному віртуальному середовищі:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q --cov=app --cov=models --cov=routes --cov=shop_options --cov-report=term-missing
```

### Результат лабораторної №9

| Показник | Попередній локальний запуск | GitHub Actions, 15.12.2026 |
|---|---:|---:|
| Успішні тести | 72 | 80 |
| Невдалі тести | 0 | 0 |
| Покриття рядків вибраних Python-модулів | 83% | 85% |
| Час pytest | — | 5,10 с |

Джерело актуального результату: [GitHub Actions, запуск №49616185445](https://github.com/The-Avangard/Lab-09/actions/runs/49616185445), коміт `8dca16428aa2ab263d7d342f5147e4394c550087`. Із 1751 виконуваного рядка 265 не покрито тестами. GitHub Actions використовує Ubuntu та Python 3.13. Покриття не включає виконання JavaScript і не є доказом відсутності всіх помилок.

Перевірено основні сценарії каталогу, API, авторизації, кошика, покупок, оренди, прав доступу, промокодів і валідації відгуків. Докладно: [TESTING.md](TESTING.md) (історичний локальний результат; потребує синхронізації з новим CI-запуском).

### Покриття за модулями (актуальний CI)

| Модуль | Рядків | Не покрито | Покриття |
|---|---:|---:|---:|
| `app.py` | 83 | 15 | 82% |
| `models.py` | 367 | 48 | 87% |
| `routes/__init__.py` | 4 | 0 | 100% |
| `routes/admin.py` | 251 | 102 | 59% |
| `routes/api_common.py` | 29 | 0 | 100% |
| `routes/api_orders.py` | 204 | 19 | 91% |
| `routes/api_products.py` | 176 | 12 | 93% |
| `routes/auth.py` | 219 | 20 | 91% |
| `routes/feedback.py` | 18 | 0 | 100% |
| `routes/shop.py` | 377 | 48 | 87% |
| `shop_options.py` | 23 | 1 | 96% |
| **Разом** | **1751** | **265** | **85%** |

### Сценарії автоматизованих тестів

| Файл | Перевірка |
|---|---|
| `test_admin.py` | CRUD, зміни цін, статуси, промокоди |
| `test_storefront.py` | Сторінки, ресурси, доступ до оренди |
| `test_auth.py` | Вхід, права на історію, покупки гостя |
| `test_rentals.py` | Тарифи, періоди та конфлікти бронювань |
| `test_home_picker.py` | Підбір моделей, ціни, доступність |
| `test_cart_preview.py` | Швидкий перегляд та оновлення кошика |
| `test_products.py` | API товарів, валідація |
| `test_orders.py` | Створення та отримання замовлень |
| `test_order_management.py` | Керування замовленнями |
| `test_lab09_features.py` | Схожі й переглянуті товари, CSRF кошика, промокоди, повтор замовлення, валідація зворотного зв'язку |

Окремі тести на JavaScript і повний E2E-прогін браузера цим звітом не підтверджено. Найбільший резерв покриття — адміністративні маршрути (`routes/admin.py`).

### Postman та перевірка API

Колекція [Lab-05.postman_collection.json](postman/Lab-05.postman_collection.json) містить запити для версій v1 і v2. Імпортуйте її в Postman, налаштуйте адресу тестового сервера та перевірте успішні й негативні сценарії. Для захищених операцій потрібна власна тестова сесія адміністратора та дійсний CSRF-токен.

| Матеріал | Посилання |
|---|---|
| Підсумок попереднього прогону Postman | [Знімок екрана](lab-reports/screenshots/Postman-report/postman-run-summary.png) |
| Swagger UI | [Знімок екрана](lab-reports/screenshots/Postman-report/swagger.png) |
| Docker: стан контейнерів і журнали | [Знімок екрана](lab-reports/screenshots/Docker-report/docker-containers-logs.png) |
| Docker: томи | [Знімок екрана](lab-reports/screenshots/Docker-report/docker-volumes.png) |
| Docker: Health Check | [Знімок екрана](lab-reports/screenshots/Docker-report/health-check.png) |

Знімки є матеріалами попередніх перевірок. Новий запуск Postman і повний браузерний прогін публічного сайту потрібно фіксувати окремо.

## Сценарій демонстрації

1. Відкрити публічну головну сторінку та `/health`.
2. Підібрати ноутбук, відкрити каталог і картку товару; показати схожі та нещодавно переглянуті товари.
3. Додати товар у кошик, змінити кількість, перевірити промокод.
4. Увійти тестовим покупцем, оформити демонстраційне замовлення, відкрити історію й повторити замовлення.
5. Створити заявку на оренду та показати перевірку дат.
6. В окремій сесії адміністратора показати керування товаром, статусом замовлення й орендою.
7. Відкрити Swagger, показати GET-запит товарів і результат GitHub Actions.

Для демонстрації використовуйте вигадані тестові контактні дані. Оплата є навчальною і не передбачає реальних фінансових операцій. Перед захистом необхідно пройти ці сценарії у браузері на публічному сайті.

## Документація

- [Архітектура та потоки даних](docs/architecture.md).
- [Посібник покупця та адміністратора](docs/user-guide.md).
- [Запуск, резервування і розгортання](docs/developer-guide.md).
- [Команди та результати тестування](TESTING.md).
- [Колекція Postman](postman/Lab-05.postman_collection.json).
- [Індивідуальні звіти та скриншоти](lab-reports/).
- [Методичні вказівки до ЛР №9](https://github.com/olroi421/course-opi-v2/blob/main/labs/lab-09.md).

## Відомі обмеження та подальший розвиток

- Оплата демонстраційна, без інтеграції платіжного сервісу.
- SQLite підходить для поточного навантаження; масштабування потребує окремих вимірювань.
- Безкоштовний хостинг потребує періодичного продовження роботи застосунку.
- Подальші покращення: винести розширені специфікації API і схему бази в окремі файли `docs/`, розширити браузерні тести, виміряти продуктивність і перевірити доступність інтерфейсу.
- Презентація PPTX/PDF та фінальна репетиція не підтверджені на момент укладання README.
- Повна перевірка публічних сценаріїв, Safari/Firefox та продуктивності не зафіксована; не заявляємо про її проведення.

## Висновки

У межах лабораторної роботи №9 розширено можливості навчального магазину, вдосконалено інтерфейс та серверну валідацію, підготовлено конфігурацію контейнерів і документацію, а також розгорнуто Flask-застосунок на PythonAnywhere. Автоматизована перевірка останньої протестованої ревізії дала 80 успішних тестів та 85% покриття вибраних Python-модулів. Командна робота з Git, тестування, документація і розгортання дозволили застосувати на практиці ключові принципи програмної інженерії.

### Рефлексія

- Відокремлення маршрутів, SQL-операцій та HTML-шаблонів спрощує підтримку й дозволяє тестувати серверну поведінку незалежно від браузерного інтерфейсу.
- Актуальні ціни й перевірки доступності мають бути відповідальністю сервера: даним з клієнта не можна довіряти без валідації.
- Окреме тестове середовище, автоматизований CI та винесення робочої бази за межі Git зменшують ризик пошкодження даних під час розробки й оновлення.
- Покриття коду — один із показників якості, а не гарантія відсутності дефектів. Важливо доповнювати тести перевіркою реальних користувацьких сценаріїв.

Перед остаточною здачею необхідно завершити презентаційні матеріали й провести демонстрацію всіх ключових сценаріїв.

## Авторство та ліцензія

Навчальний командний проєкт студентів ІПЗ-22. Окрема ліцензія на код у репозиторії наразі не зазначена; умови розповсюдження мають бути погоджені авторами з урахуванням прав на сторонні бібліотеки та зображення.
