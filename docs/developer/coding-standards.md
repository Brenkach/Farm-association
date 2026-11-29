---
owner: Denys Brenkach
status: published
review_date: 2027-02-27
tags: [ops]
---
# Стандарти коду

Правила, які перевіряються автоматично, а не «на око».

| Стандарт | Інструмент | Де спрацьовує |
|---|---|---|
| Цикломатична складність функції не більше 10 | Lizard (`git-hooks/pre-commit`, виняткові функції в `whitelizard.txt`) | локальний коміт |
| Когнітивна складність не більше 15 | `flake8 --select=CCR --max-cognitive-complexity=15` | перевірка якості |
| Секрети не в репозиторії | Gitleaks (`pre-commit`, job `secret-scan`) | коміт і CI |
| Вразливості залежностей | `pip-audit -r requirements.txt` | CI |
| Відтворювані залежності | `--require-hashes`, закріплені версії | збірка образу й CI |
| Незмінні версії дій CI | GitHub Actions закріплені за SHA | `.github/workflows/` |
| Інженерні коміти | `type(scope): опис`, стани Baseline, FAIL, PASS окремими комітами | рев'ю |

Конвеєр і Quality Gates описані в [ISD, CI/CD](../architecture/isd.md#6-cicd-конвеєр). Як вносити зміни: [CONTRIBUTING](CONTRIBUTING.md).
