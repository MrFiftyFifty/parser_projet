# Hacker News Parser

Джанго-приложение для парсинга статей с Hacker News с REST API и админ-панелью.

## Быстрый старт

```bash
cd /home/mrfiftyfifty/news_parser_project
source venv/bin/activate

# Создать суперпользователя
python manage.py createsuperuser

# Запустить сервер
python manage.py runserver
```

**Доступ:**
- Главная: http://127.0.0.1:8000/
- Админка: http://127.0.0.1:8000/admin/
- API: http://127.0.0.1:8000/api/

## Использование

### 1. Создать задачу парсинга
В админке создайте ParseTask с URL `https://news.ycombinator.com/`

### 2. Запустить парсер

```bash
# Запустить все активные задачи
python manage.py runparser --all

# Или конкретную задачу
python manage.py runparser --task-id 1
```

### 3. Просмотр данных
- **Веб**: http://127.0.0.1:8000/
- **Админка**: http://127.0.0.1:8000/admin/parser_app/article/
- **API**: http://127.0.0.1:8000/api/articles/

## API примеры

```bash
# Список статей
curl http://127.0.0.1:8000/api/articles/

# Фильтр по автору
curl "http://127.0.0.1:8000/api/articles/?author=pg"

# Поиск
curl "http://127.0.0.1:8000/api/articles/?search=python"
```

## Технологии

- Django 5.2 + Django REST Framework
- BeautifulSoup4 для парсинга
- SQLite база данных
- Requests для HTTP запросов
