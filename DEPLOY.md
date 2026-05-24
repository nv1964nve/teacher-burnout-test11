# Публикация теста в интернете

Репозиторий уже на GitHub: https://github.com/nv1964nve/teacher-burnout-test

После публикации ссылки такие:

| Роль | Адрес |
|------|--------|
| Участник | `https://ВАШ-ДОМЕН/` |
| Администратор | `https://ВАШ-ДОМЕН/admin/login` |

Пароль администратора по умолчанию: `admin123` (смените через переменную окружения `ADMIN_PASSWORD`).

---

## Вариант 1 — PythonAnywhere (рекомендуется вместо Render)

Подходит для Flask, отвечает стабильнее, на бесплатном тарифе **сохраняется SQLite** (`results.db`).

1. Регистрация: https://www.pythonanywhere.com/registration/
2. **Web** → **Add a new web app** → **Manual configuration** → **Python 3.10** (или 3.11).
3. На вкладке **Web** в разделе **Code** укажите путь к проекту, например:  
   `/home/ВАШ_ЛОГИН/teacher-burnout-test`
4. Откройте **Consoles** → **Bash** и выполните:

```bash
cd ~
git clone https://github.com/nv1964nve/teacher-burnout-test.git
cd teacher-burnout-test
pip install --user -r requirements.txt
```

5. В файле WSGI (ссылка на сервере «WSGI configuration file») замените содержимое на:

```python
import sys
import os

project_home = "/home/ВАШ_ЛОГИН/teacher-burnout-test"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ.setdefault("ADMIN_PASSWORD", "admin123")

from web_app import app as application
```

(подставьте свой логин вместо `ВАШ_ЛОГИН`)

6. **Web** → **Reload** вашего приложения.

**Адрес:** `https://ВАШ_ЛОГИН.pythonanywhere.com/`  
**Админ:** `https://ВАШ_ЛОГИН.pythonanywhere.com/admin/login`

Ограничение бесплатного тарифа: сайт «засыпает», если долго нет посещений; для учебного тестирования обычно достаточно.

---

## Вариант 2 — Railway

1. https://railway.app/ → вход через GitHub.
2. **New Project** → **Deploy from GitHub repo** → `teacher-burnout-test`.
3. В настройках сервиса добавьте переменные:
   - `ADMIN_PASSWORD` = ваш пароль
   - `SECRET_KEY` = любая длинная случайная строка
4. **Start command** (если не подхватился автоматически):

```
gunicorn web_app:app --bind 0.0.0.0:$PORT
```

5. **Settings** → **Generate Domain** — получите URL вида `https://….up.railway.app`.

Бесплатный лимит по кредитам (~5 $/мес); для небольшой нагрузки хватает.

---

## Вариант 3 — Koyeb

1. https://www.koyeb.com/ → GitHub → репозиторий `teacher-burnout-test`.
2. Тип: **Web service**, сборка: **Buildpack**, порт: **8000** или переменная `PORT`.
3. Команда запуска:

```
gunicorn web_app:app --bind 0.0.0.0:8000
```

4. Переменные: `ADMIN_PASSWORD`, `SECRET_KEY`.

Домен: `https://ваш-сервис-….koyeb.app`.

---

## Вариант 4 — Render (если снова заработает)

Файл `render.yaml` в проекте уже есть.

1. https://dashboard.render.com/ → **New** → **Blueprint** → репозиторий GitHub.
2. Дождитесь **Live**.

Минус бесплатного тарифа: диск может обнуляться при перезапуске.

---

## Вариант 5 — ваш ПК + интернет (без регистрации на хостинге)

```powershell
cd C:\Users\nv202\teacher-burnout-test
.\start_online.ps1
```

В окне появится ссылка `https://….trycloudflare.com` — см. также `HOSTING.txt`.  
Пока ПК включён и скрипт запущен.

---

## Локально на компьютере

```powershell
cd C:\Users\nv202\teacher-burnout-test
py -m pip install -r requirements.txt
py web_app.py
```

- Участник: http://127.0.0.1:5000/
- Админ: http://127.0.0.1:5000/admin/login

---

## Сравнение

| Платформа | Бесплатно | Постоянная ссылка | SQLite сохраняется |
|-----------|-----------|-------------------|---------------------|
| PythonAnywhere | да | `логин.pythonanywhere.com` | да |
| Railway | лимит кредитов | да | нет* |
| Koyeb | да (лимиты) | да | нет* |
| Render | да | да | нет* |
| Cloudflare Tunnel (ПК) | да | меняется при перезапуске | да |

\* на бесплатных PaaS диск часто временный — результаты могут пропасть после перезапуска. Для архива результатов используйте экспорт Excel в админке.
