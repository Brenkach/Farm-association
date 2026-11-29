# Changelog документації

Формат: [Keep a Changelog](https://keepachangelog.com/uk/1.1.0/). Версії документації мають теги `docs-vX.Y`.

## [2.0] - 2026-11-29

### Додано

- Піраміда документації з чотирьох рівнів, MkDocs Material, сайт на GitHub Pages.
- Контракт OpenAPI 3.0.3 (`docs/api/openapi.yaml`), правила Spectral, Swagger UI.
- ADR-0003 «Documentation as Code», CI-конвеєр `docs`, чекліст DoD «docs-or-don't-merge».
- Скрипт перевірки прострочених `review_date` (`scripts/docs_review_audit.py`).

### Змінено

- Документи SDD, ISD переміщені до `docs/architecture/`, решта до `docs/developer/`.
- Застарілий шлях `developer/setup.md` перенаправляється на `developer/local-setup.md`.

## [1.0] - 2026-11-22

### Додано

- SDD, ISD, ADR-0001, ADR-0002, регламент підтримки, пакет передачі проєкту (лаба 10).
