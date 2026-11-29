---
owner: Denys Brenkach
status: published
review_date: 2027-05-28
tags: [architecture]
---
# Матриця покриття аудиторій

Власник: Denys Brenkach · Остання перевірка: 2026-11-22

| Аудиторія | Ключові питання | Документ-відповідь | Статус |
|---|---|---|---|
| Новачок | Як запустити проєкт локально? Що де лежить? | [README](../index.md) (швидкий старт, онбординг) | покрито |
| Розробник | З якими компонентами взаємодіє мій модуль? Які є API? | [SDD §3, §5](../architecture/sdd.md) | покрито |
| Розробник | Чому обрано PostgreSQL і Flask? | [ADR-0001](../architecture/adr/0001-postgresql-as-data-store.md), [ADR-0002](../architecture/adr/0002-flask-server-rendered-monolith.md) | покрито |
| QA | Де описані контракти поведінки для перевірок? | [SDD §5](../architecture/sdd.md), каталог `tests/` | покрито |
| DevOps | Як розгорнути, відкотити реліз, що в CI? | [ISD §2, §6, §9](../architecture/isd.md) | покрито |
| DevOps | Які RTO/RPO і як відновити БД? | [ISD §8](../architecture/isd.md) | покрито |
| Бізнес | Що система робить і для кого? | [README](../index.md), [SDD §1](../architecture/sdd.md) | покрито |

Прогалини до початку роботи: README не мав опису призначення, швидкого старту й онбордингу (закрито в цьому комміті).
