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

## Definition of Done: документація (docs-or-don't-merge)

Pull request не зливається, поки не виконано всі пункти:

- [ ] Зміна коду, що змінює поведінку, портів, змінних оточення, схеми БД або API, супроводжується змінами в `docs/` у тому самому PR.
- [ ] Зміна API відображена в `docs/api/openapi.yaml`, версія контракту підвищена за SemVer.
- [ ] Нове архітектурне рішення має ADR із наступним номером, а замінене рішення отримало статус `Superseded`.
- [ ] Нова або змінена сторінка має front matter (`owner`, `status`, `review_date`, `tags`).
- [ ] Є нова сторінка, додана в `nav` у `mkdocs.yml`.
- [ ] CI `docs` зелений: markdownlint, `mkdocs build --strict`, Spectral.
- [ ] Рев'ю власника з `.github/CODEOWNERS` отримано.
