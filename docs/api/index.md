---
owner: Denys Brenkach
status: published
review_date: 2027-02-27
tags: [api]
---

# API Docs

Рівень 3: «як інтегруватися?». Єдине джерело істини про API: контракт [`openapi.yaml`](openapi.yaml) (OpenAPI 3.0.3, версія 1.0.0 за SemVer). Інтерактивна документація нижче генерується з нього автоматично, ручних копій немає.

## Правила контракту

- Усі помилки мають єдиний формат `{"error": "<КОД>"}` (схема `Error`).
- Усі маршрути, крім `/health`, потребують сесії після входу через `/login`.
- Кожна операція має опис, а кожна властивість схеми має приклад. Це перевіряє Spectral (`.spectral.yaml`).
- Зміна поведінки API без зміни `openapi.yaml` вважається дефектом (див. [CONTRIBUTING](../developer/CONTRIBUTING.md)).

Проєктний опис API-маршрутів: [SDD, API-контракти](../architecture/sdd.md#5-api-контракти).

## Інтерактивна специфікація

<swagger-ui src="openapi.yaml"/>
