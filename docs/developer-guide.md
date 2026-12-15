# Запуск і супровід AVANGARD SHOP

## Розробка у Windows

Виконайте команди в корені проєкту в PowerShell
з Python 3.13 або 3.14.

```powershell
py -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements-dev.txt
$env:DATABASE = Join-Path $PWD 'data/dev.sqlite'
$env:SECRET_KEY = & ./.venv/Scripts/python.exe -c "import secrets; print(secrets.token_hex(32))"
./.venv/Scripts/python.exe -m flask --app app create-admin
./.venv/Scripts/python.exe app.py
```

Створення адміністратора потрібне один раз на базу.

Відкрийте http://127.0.0.1:5000/health.

Змінні цього прикладу діють у поточній сесії PowerShell.

Для повторного запуску використовуйте той самий шлях
до бази. Зміна ключа завершує попередні сесії.

## Розгортання

1. Виконайте [тести](../TESTING.md).
   Скопіюйте `.env.example` у `.env` на сервері.
   Згенеруйте окремий `SECRET_KEY`, залиште `FLASK_DEBUG=0`.
   Не публікуйте `.env`.

2. Налаштуйте TLS на зовнішньому проксі.
   Обмежте доступ до внутрішнього HTTP-порту та встановіть
   `SESSION_COOKIE_SECURE=1` для HTTPS.
   Для локального HTTP залиште `0`.

3. Запустіть контейнери.

```sh
docker compose up -d --build --wait
docker compose ps
```

Перевірте `/health`, `/catalog` та `/api/v1/products`.

За помилки перегляньте журнали.

```sh
docker compose logs --tail 60 web nginx
```

4. Створіть адміністратора.

```sh
docker compose exec web flask --app app create-admin
```

Перевірте вхід і доступ до адмінпанелі
з обох ролей.

## Резервування

Перед оновленням запишіть поточну ревізію.

```sh
git rev-parse HEAD
```

Створіть резервну копію бази.

```sh
docker compose exec web python scripts/manage_database.py backup
```

Скопіюйте файл за виведеним шляхом у захищений каталог
поза репозиторієм, підставивши фактичні шляхи.

```sh
docker compose cp web:/шлях/до/копії.db ../backup.db
```

## Відкат

Для відкату зупиніть запис, збережіть поточний стан,
розгорніть попередню ревізію та перевірте сумісність схеми.

Якщо потрібне відновлення, зупиніть web.

```sh
docker compose stop web
```

Виконайте відновлення з реальною назвою копії в томі.

```sh
docker compose run --rm --no-deps web python scripts/manage_database.py restore /app/data/backups/ім’я.db
```

Повторно запустіть сервіси.

```sh
docker compose up -d --wait
```

Перевірте `/health` та контрольний запис.

## Зупинка

```sh
docker compose down
```

Параметр `-v` видаляє том із базою.
Для звичайної зупинки його використовувати не потрібно.