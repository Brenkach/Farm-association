---
owner: Denys Brenkach
status: published
review_date: 2027-02-27
tags: [ops]
---
# Внесок у проєкт (CONTRIBUTING)

Власник документа: Denys Brenkach. Рівень 2 піраміди: «як приєднатися до розробки?».

## Робочий процес

1. Створіть гілку від `main`: `feature/<коротко>` або `lab<N>` для навчальних етапів.
2. Вносьте зміни малими комітами за конвенцією `type(scope): опис`, наприклад `docs(ci): restore strict build pipeline, PASS`.
3. Перед комітом локальний хук перевіряє складність функцій (CC не більше 10), а `pre-commit` шукає секрети (Gitleaks). Деталі: [стандарти коду](coding-standards.md).
4. Відкрийте pull request. Зміни в `docs/` обов'язково проходять рев'ю власника з файлу `.github/CODEOWNERS`.
5. Злиття можливе лише після зеленого конвеєра CI.

## Де що описано

- Запуск середовища: [локальне середовище](local-setup.md).
- Як влаштована система: [SDD](../architecture/sdd.md), [ISD](../architecture/isd.md), [ADR](../architecture/adr/index.md).
- Хто відповідає за документи й як часто їх переглядають: [регламент підтримки](maintenance.md).
