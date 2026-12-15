# Розгортання AVANGARD SHOP на PythonAnywhere

Документація лабораторної роботи №9 · ІПЗ-22

## 1. Публічний застосунок

| Ресурс | Адреса |
|---|---|
| Сайт | <https://skydreammer.pythonanywhere.com/> |
| Каталог | <https://skydreammer.pythonanywhere.com/catalog> |
| Перевірка стану | <https://skydreammer.pythonanywhere.com/health> |
| REST API v1 | <https://skydreammer.pythonanywhere.com/api/v1/products> |
| REST API v2 | <https://skydreammer.pythonanywhere.com/api/v2/products> |
| Swagger UI | <https://skydreammer.pythonanywhere.com/apidocs/> |
| Специфікація Swagger | <https://skydreammer.pythonanywhere.com/apispec_1.json> |
| Репозиторій | <https://github.com/The-Avangard/Lab-09> |

Початкове розгортання виконано 15.12.2026. Під час перевірки головна сторінка відобразилася зі стилями та зображенням ноутбука, а `/health` повернув `healthy` і `connected`. Це підтверджує доступність застосунку та з'єднання з SQLite, але не є повним функціональним тестом.

## 2. Вибір платформи та архітектура

PythonAnywhere обрано для навчального Flask-застосунку, оскільки він дозволяє запускати WSGI-застосунок без окремого VPS та зберігати SQLite у файловій системі облікового запису. Код, секретний ключ і база даних зберігаються окремо. Docker Compose залишається альтернативним способом запуску; на цьому хостингу контейнери проєкту не запускаються.

```mermaid
flowchart LR
    B[Браузер] -->|HTTPS| P[PythonAnywhere]
    P -->|Статичні запити| S[static/]
    P -->|Динамічні запити| W[WSGI]
    W --> F[Flask app.py]
    F --> R[Blueprints]
    R --> T[Jinja2 HTML]
    R --> A[REST API JSON]
    R --> M[models.py]
    M --> D[(SQLite поза Git)]
```

| Компонент | Конфігурація |
|---|---|
| Python | 3.13 (під час встановлення: 3.13.1) |
| Flask | 3.1.3 |
| WSGI | Manual configuration |
| Віртуальне середовище | `avangard` |
| База даних | SQLite, окремий файл поза репозиторієм |
| HTTPS | Force HTTPS увімкнено |
| Debug | Вимкнено |

## 3. Підготовка середовища

Відкрити [PythonAnywhere](https://www.pythonanywhere.com/) → **Consoles** → **Bash**. Під час першого встановлення виконати:

```bash
cd "$HOME"
git clone https://github.com/The-Avangard/Lab-09.git
cd Lab-09
mkvirtualenv --python=/usr/bin/python3.13 avangard
python -m pip install -r requirements.txt
python -m flask --version
```

Якщо репозиторій і середовище вже існують, повторно клонувати та створювати їх не потрібно. Достатньо `workon avangard` і `cd ~/Lab-09`.

## 4. Створення вебзастосунку

У вкладці **Web** вибрати **Add a new web app** → **Manual configuration** → **Python 3.13**. Указати такі параметри (шляхи наведено для облікового запису SkyDreammer; для іншого користувача їх потрібно змінити):

| Поле | Значення |
|---|---|
| Source code | `/home/SkyDreammer/Lab-09` |
| Working directory | `/home/SkyDreammer/Lab-09` |
| Virtualenv | `/home/SkyDreammer/.virtualenvs/avangard` |
| WSGI configuration file | `/var/www/skydreammer_pythonanywhere_com_wsgi.py` |

## 5. Приватні дані та конфігурація

У Bash створити приватний каталог для даних і постійний ключ сесій:

```bash
mkdir -p "$HOME/avangard-data"
chmod 700 "$HOME/avangard-data"
umask 077
test -f "$HOME/avangard-data/secret_key" || python -c 'import secrets; print(secrets.token_hex(32))' > "$HOME/avangard-data/secret_key"
chmod 600 "$HOME/avangard-data/secret_key"
```

Ключ генерується один раз. Не потрібно показувати його в консолі, документації або комітах. База створюється застосунком при ініціалізації. Каталог `avangard-data` не входить до репозиторію.

| Змінна | Призначення | Значення на хостингу |
|---|---|---|
| `DATABASE` | Абсолютний шлях до бази | `/home/SkyDreammer/avangard-data/database.db` |
| `SECRET_KEY` | Підпис сесій Flask | Зчитується з приватного файлу `secret_key` |
| `SESSION_COOKIE_SECURE` | Передавання cookie через HTTPS | `1` |
| `FLASK_DEBUG` | Режим налагодження | `0` |

Змінні мають бути встановлені до імпорту `app`, оскільки конфігурація та ініціалізація бази виконуються під час імпорту.

## 6. Налаштування WSGI

У вкладці **Web** відкрити посилання **WSGI configuration file** та замінити початковий код:

```python
import os
import sys

path = '/home/SkyDreammer/Lab-09'

if path not in sys.path:
    sys.path.insert(0, path)

with open('/home/SkyDreammer/avangard-data/secret_key') as f:
    os.environ['SECRET_KEY'] = f.read().strip()

os.environ['DATABASE'] = '/home/SkyDreammer/avangard-data/database.db'
os.environ['FLASK_DEBUG'] = '0'
os.environ['SESSION_COOKIE_SECURE'] = '1'

from app import app as application
```

Зберегти файл кнопкою **Save**. Ім'я `application` використовується WSGI-сервером; попередження редактора про невикористаний імпорт не є помилкою запуску.

## 7. Статичні файли та HTTPS

У розділі **Static files** указати:

| URL | Directory |
|---|---|
| `/static/` | `/home/SkyDreammer/Lab-09/static` |

У розділі **Security** увімкнути **Force HTTPS**. Після збереження натиснути **Reload** у вкладці Web. Відкрити сайт та `/health`.

Очікувана відповідь HTTP 200:

```json
{
  "database": "connected",
  "status": "healthy"
}
```

При недоступності бази маршрут може повернути HTTP 503 зі значеннями `unhealthy` та `unavailable`.

## 8. Створення адміністратора

Адміністратор створюється в тій самій базі, яку використовує WSGI. У новій Bash-консолі виконати:

```bash
workon avangard
cd ~/Lab-09
export DATABASE="$HOME/avangard-data/database.db"
export SECRET_KEY="$(cat "$HOME/avangard-data/secret_key")"
export SESSION_COOKIE_SECURE=1 FLASK_DEBUG=0
python -m flask --app app create-admin --name "Admin" --email "admin@example.invalid"
```

Замінити демонстраційну адресу на власну окрему адресу адміністратора. Команда інтерактивно запитує пароль двічі; використовувати унікальний надійний пароль. Вивід `Акаунт адміністратора створено.` означає успішне створення запису. Повторний запуск для вже наявної адреси не потрібен.

Сторінка входу: `/account/login`, адміністративна панель: `/admin/`. Паролі, ключі та реальні дані користувачів не публікуються. Адміністративні операції в API потребують відповідної ролі й токена CSRF для запитів, що змінюють дані.

## 9. Оновлення після комітів GitHub

Коміт у GitHub сам по собі не оновлює встановлений на PythonAnywhere код. Перед оновленням перевірити стан робочої копії та створити резервну копію бази:

```bash
workon avangard
cd ~/Lab-09
export DATABASE="$HOME/avangard-data/database.db"
umask 077
git status --short
git rev-parse HEAD
python scripts/manage_database.py backup
```

Записати попередню ревізію. Якщо є незбережені зміни або резервування завершилося помилкою, не продовжувати автоматично. За чистої робочої копії та успішного резервування виконати:

```bash
git pull --ff-only origin main
python -m pip install -r requirements.txt
```

У вкладці **Web** натиснути **Reload** і повторити контрольні перевірки. Дані та ключ лежать поза Git, тому звичайне оновлення файлів коду їх не замінює. Зміни схеми бази можуть вимагати окремої перевірки сумісності.

## 10. Резервування та відновлення

Скрипт `scripts/manage_database.py` використовує SQLite Backup API та перевіряє цілісність копії. За замовчуванням копії створюються у `~/avangard-data/backups/` з часовою позначкою UTC. Зберігати копії приватно, періодично контролювати вільне місце.

```bash
workon avangard
cd ~/Lab-09
export DATABASE="$HOME/avangard-data/database.db"
umask 077
python scripts/manage_database.py backup
```

Відновлення — лише під час узгодженого технічного обслуговування, коли зупинено всі процеси та запити, що використовують базу. Перед відновленням перевірити сумісність версії коду і схеми. Скрипт створює додаткову копію поточної бази перед заміною.

```bash
python scripts/manage_database.py restore /absolute/path/to/backup.sqlite3
```

Підставити реальний шлях до перевіреної копії; `DATABASE` має вказувати на потрібну базу. Після завершення знову запустити сайт та перевірити `/health` і контрольні записи. Фактичне відновлення публічної бази в межах початкового розгортання не проводилося.

## 11. Типові проблеми

| Симптом | Причина / рішення |
|---|---|
| `Could not import 'app'` або `No such command 'create-admin'` | Активувати `workon avangard`, перейти в `~/Lab-09`, перевірити `python -m flask --version`. |
| `UnicodeDecodeError` при інтерактивному введенні | Передати ім'я та email аргументами `--name` і `--email`, використовувати англійську розкладку для пароля. |
| Акаунт створено, але вхід не працює | Перевірити, що CLI та WSGI використовують той самий файл `DATABASE`, звірити email і пароль. За потреби виконати авторизоване відновлення пароля без видалення бази. |
| Сторінка помилки сервера | Відкрити **Web → Error log**, перевірити останній traceback, шлях WSGI і залежності. |
| Сайт без стилів або локальних зображень | Перевірити mapping `/static/` та виконати Reload. |
| Зміни на GitHub не відображаються | Виконати процедуру оновлення з розділу 9. |
| Swagger відкривається, але Try it out звертається через HTTP | У поточному `app.py` задано `schemes: ['http']`. Для публічного HTTPS потрібно узгодити схему Swagger з середовищем та перевірити повторно. Це відома потенційна проблема, а не підтверджена помилка публічного Swagger. |

## 12. Контроль після розгортання

| Перевірка | Стан |
|---|---|
| Головна сторінка через HTTPS | Підтверджено 15.12.2026 |
| `/health` — healthy / connected | Підтверджено 15.12.2026 |
| Початкове завантаження CSS та зображень | Підтверджено на головній |
| Створення адміністратора | Підтверджено в консолі |
| Авторизація, доступ адміністратора і заборона доступу гостю | Контроль перед захистом |
| Каталог, пошук, фільтри, картка товару | Контроль перед захистом |
| Кошик, промокод, тестове замовлення, історія та повтор замовлення | Контроль перед захистом |
| Оренда і конфлікти дат, зміна статусів | Контроль перед захистом |
| API v1/v2 та Swagger | Контроль перед захистом |
| Мобільний вигляд публічного сайту | Контроль перед захистом |

Використовувати вигадані дані покупця для демонстрації; оплата є навчальною і не здійснює реальних списань. Для автоматизованих тестів використовувати окрему тимчасову базу, не публічну.

## 13. Обмеження та супровід

- На безкоштовному обліковому записі потрібно періодично продовжувати роботу застосунку у вкладці Web. На момент створення панель показувала дату деактивації 15.01.2027; актуальну дату слід перевіряти в панелі.
- SQLite підходить для навчального навантаження. Для масштабування слід оцінити конкурентний запис, навантаження та можливість переходу на серверну СУБД.
- Публічний сайт не є доказом проходження всіх сценаріїв чи гарантією безперебійної роботи; після кожного оновлення потрібні контрольні перевірки.
- Не публікувати базу, резервні копії, паролі, секретний ключ та журнали з конфіденційними даними.

## Пов'язані документи

- [README проєкту](../README.md)
- [Архітектура](architecture.md)
- [Посібник розробника](developer-guide.md)
- [Посібник користувача](user-guide.md)
- [Тестування](../TESTING.md)
- [Методичні рекомендації ЛР №9](https://github.com/olroi421/course-opi-v2/blob/main/labs/lab-09.md)

Розгортання виконав Назар Грицюк (Developer), ІПЗ-22.
