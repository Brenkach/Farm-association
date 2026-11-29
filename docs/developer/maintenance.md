---
owner: Denys Brenkach
status: published
review_date: 2027-02-27
tags: [ops]
---
# Регламент підтримки документації (Documentation Maintenance Regime)

## Правило

**Зміна коду = зміна документації.** Жодне злиття в основну гілку не проходить, якщо зачеплені документи не оновлено. Нове публічне API оновлює SDD §5, зміна розгортання або CI оновлює ISD, зміна призначення чи запуску оновлює README, нове рішення отримує новий ADR (старе позначається `Superseded`, а не переписується).

## Таблиця власників і циклів

| Документ | Категорія | Власник | Цикл перегляду | Дата останнього перегляду |
|---|---|---|---|---|
| README.md | експлуатаційна | Denys Brenkach | 90 днів | 2026-11-22 |
| docs/architecture/isd.md | експлуатаційна | Denys Brenkach | 90 днів | 2026-11-22 |
| docs/developer/maintenance.md | експлуатаційна | Denys Brenkach | 90 днів | 2026-11-22 |
| docs/architecture/sdd.md | архітектурна | Denys Brenkach | 180 днів | 2026-11-22 |
| docs/developer/audience-matrix.md | архітектурна | Denys Brenkach | 180 днів | 2026-11-22 |
| docs/architecture/adr/0001-postgresql-as-data-store.md | архітектурна | Denys Brenkach | 180 днів | 2026-11-22 |
| docs/architecture/adr/0002-flask-server-rendered-monolith.md | архітектурна | Denys Brenkach | 180 днів | 2026-11-22 |

Пороги: операційні документи не старші за 90 днів, архітектурні не старші за 180. Перевірка: `python3 doc_audit.py`.
