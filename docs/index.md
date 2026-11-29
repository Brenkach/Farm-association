---
owner: Denys Brenkach
status: published
review_date: 2027-02-27
tags: [ops]
---
# Farm-association: база знань

Веб-платформа асоціації фермерських господарств (Flask, PostgreSQL 15, Docker Compose). Документація зібрана за принципом Documentation as Code: Markdown у Git, обов'язкове рев'ю власника, автоматична збірка й публікація.

## Чотири рівні документації

| Рівень | Питання аудиторії | Де |
|---|---|---|
| 1. README | Що це і як запустити? | [README у репозиторії](https://github.com/Brenkach/Farm-association#readme) |
| 2. Developer Docs | Як приєднатися до розробки? | [Внесок у проєкт](developer/CONTRIBUTING.md), [локальне середовище](developer/local-setup.md), [стандарти коду](developer/coding-standards.md) |
| 3. API Docs | Як інтегруватися? | [Огляд API](api/index.md) |
| 4. Architecture Docs | Чому система влаштована саме так? | [Огляд архітектури](architecture/index.md), [SDD](architecture/sdd.md), [ISD](architecture/isd.md), [ADR](architecture/adr/index.md) |

Кожен факт живе в одному місці (Single Source of Truth): швидкий старт тільки в README, архітектура тільки в SDD/ISD, рішення тільки в ADR, API тільки в OpenAPI-контракті. Інші сторінки посилаються на них, а не копіюють.
[Зламане посилання](missing-page.md)
