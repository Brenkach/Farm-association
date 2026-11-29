---
owner: Denys Brenkach
status: published
review_date: 2027-05-28
tags: [architecture, adr]
adr_status: Accepted
---
# ADR-0003: Documentation as Code (MkDocs Material і GitHub Pages)

- Статус: Accepted
- Дата: 2026-11-29
- Власник: Denys Brenkach

## Контекст

Після лаби 10 документи жили окремими Markdown-файлами без збірки: нічого не перевіряло мертві посилання, дати перегляду й узгодженість із кодом. Застаріла документація вводить в оману сильніше, ніж відсутня.

## Розглянуті альтернативи

1. **GitHub Wiki або Notion**: зручно редагувати, але немає рев'ю через pull request і прив'язки до релізів коду.
2. **Sphinx (reStructuredText)**: потужний, але вища вхідна складність, мова розмітки відрізняється від наявних Markdown-файлів.
3. **MkDocs Material + GitHub Pages (обрано)**: Markdown лишається, є пошук, діаграми Mermaid, strict-збірка, безкоштовний хостинг.

## Рішення

Документація лежить у `docs/`, збирається `mkdocs build --strict` у GitHub Actions і публікується на GitHub Pages. Кожна сторінка має front matter з `owner`, `status`, `review_date`, зміни в `docs/` потребують рев'ю власника (CODEOWNERS).

## Наслідки

- Плюси: дефект документації (мертве посилання, сторінка поза навігацією) зупиняє збірку так само, як червоний тест.
- Мінуси: ще один конвеєр CI і залежності для підтримки (`requirements-docs.txt`).
- Пов'язано: [ADR-0002](0002-flask-server-rendered-monolith.md), [ISD, CI/CD](../isd.md#6-cicd-конвеєр), [регламент](../../developer/maintenance.md).
