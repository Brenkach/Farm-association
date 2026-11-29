---
owner: Denys Brenkach
status: published
review_date: 2027-05-28
tags: [architecture, adr]
---
# Кущ архітектурних рішень (ADR)

Канон: наскрізна нумерація (`ADR-0001`, `ADR-0002`, ...), життєвий цикл `Proposed → Accepted → Superseded`. Запис незмінний: нове рішення отримує новий номер, а старе лише змінює статус на `Superseded` з посиланням на наступника. Історія доступна через Git.

| № | Рішення | Статус | Дата | Пов'язані документи |
|---|---|---|---|---|
| [ADR-0001](0001-postgresql-as-data-store.md) | PostgreSQL як сховище даних | Accepted | 2026-09-16 | [SDD](../sdd.md), [ISD](../isd.md) |
| [ADR-0002](0002-flask-server-rendered-monolith.md) | Монолітний Flask із серверним рендерингом | Accepted | 2025-12-03 | [SDD](../sdd.md) |
| [ADR-0003](0003-documentation-as-code.md) | Documentation as Code: MkDocs Material і GitHub Pages | Accepted | 2026-11-29 | [CONTRIBUTING](../../developer/CONTRIBUTING.md), [ISD](../isd.md) |

Назад: [Architecture Docs](../index.md).
