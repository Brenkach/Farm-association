---
owner: Denys Brenkach
status: published
review_date: 2027-02-27
tags: [ops]
---
# Локальне середовище розробника

Короткий швидкий старт для користувача лежить у README, тут лише деталі для розробника.

## Вимоги

Docker і Docker Compose, Python 3.12 для запуску тестів поза контейнером, Git.

## Кроки

1. `cp .env.example .env` і заповніть змінні (`PG_*`, `SECRET_KEY`, `ADMIN_PASSWORD`). Файл `.env` ігнорується Git, значення в репозиторій не потрапляють. Перелік змінних: [ISD, середовища та змінні](../architecture/isd.md#3-середовища-та-змінні-оточення).
2. `docker compose up --build`: сервіс `web` чекає, поки БД стане healthy.
3. Перевірка готовності: `GET http://localhost:5002/health`.
4. Тести: `python3 -m pytest tests/ -q`.
5. Локальний хук складності: `git config core.hooksPath git-hooks` (або копія `git-hooks/pre-commit` у `.git/hooks`).
6. Документація локально: `pip install -r requirements-docs.txt`, потім `mkdocs serve` і відкрити `http://127.0.0.1:8000`.

Топологія й порти: [ISD, топологія](../architecture/isd.md#2-топологія-розгортання).
