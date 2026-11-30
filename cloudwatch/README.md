# Моніторинг Farm API в Amazon CloudWatch (LocalStack)

Три екземпляри Farm API за nginx (ЛР-9) публікують метрики запитів у CloudWatch. Над метриками налаштовано два CloudWatch Alarm зі сповіщеннями через SNS. Сценарій навантаження проводить систему через кілька режимів, а звіт читає метрики з CloudWatch, рахує показники й будує графіки.

## Архітектура

```mermaid
flowchart LR
    T["tools<br/>experiment.py"] -->|"HTTP"| N["nginx"]
    N --> A1["app1"] & A2["app2"] & A3["app3"]
    subgraph LS["LocalStack"]
        CW["CloudWatch<br/>namespace FarmAPI"]
        AL["Alarm<br/>error-rate, latency"]
        SNS["SNS topic"] --> SQS["SQS queue"]
        DDB[("DynamoDB")]
    end
    A1 & A2 & A3 -->|"PutMetricData<br/>кожні 10 с"| CW
    A1 & A2 & A3 --> DDB
    CW --> AL -->|"ALARM / OK"| SNS
    R["tools<br/>report.py"] -->|"GetMetricData<br/>GetMetricStatistics"| CW
```

## Метрики

Кожен екземпляр рахує запити (крім `/health`) у 10-секундних вікнах, вирівняних за годинником, і після кожного вікна надсилає їх одним викликом `PutMetricData` (`balancer/app/metrics.py`). Namespace `FarmAPI`, роздільність 1 с.

| Метрика | Одиниця | Значення за вікно |
| --- | --- | --- |
| `Requests` | Count | кількість оброблених запитів |
| `Errors` | Count | кількість відповідей 5xx |
| `ErrorRate` | Percent | частка помилок |
| `Latency` | Milliseconds | середній час обробки |
| `LatencyMax` | Milliseconds | найдовший запит |
| `LatencySum` | Milliseconds | сумарний час обробки |

Кожна метрика має два варіанти виміру: `Service=farm-api` — увесь сервіс (значення трьох екземплярів додаються) і `Instance=app1…app3` — окремий екземпляр.

Середній час за довгий інтервал рахується як `Sum(LatencySum) / Sum(Requests)`, частка помилок — `Sum(Errors) / Sum(Requests)`.

## Alarm

| Alarm | Умова | Період |
| --- | --- | --- |
| `farm-api-high-error-rate` | `ErrorRate` Average > 10 % | 30 с, 1 період |
| `farm-api-high-latency` | `Latency` Average > 250 мс | 30 с, 1 період |

`TreatMissingData = notBreaching`: якщо трафіку немає, alarm не спрацьовує. При переході в `ALARM` і назад в `OK` alarm надсилає повідомлення в SNS-топік `farm-api-alarms`, на який підписана черга SQS `farm-api-alarm-notifications`.

## Сценарій навантаження

`scripts/experiment.py` подає навантаження на `/work` через nginx:

| Фаза | Тривалість | Клієнтів | Обробка | Помилки |
| --- | --- | --- | --- | --- |
| Звичайне навантаження | 80 с | 4 (пауза 0,1 с) | 20 мс | 0 % |
| Пікове навантаження | 80 с | 12 (без пауз) | 20 мс | 0 % |
| Підвищена кількість помилок | 80 с | 4 | 20 мс | 30 % |
| Підвищена затримка | 80 с | 4 | 400 мс | 0 % |
| Відновлення | 90 с | 4 | 20 мс | 0 % |

Помилки й затримку задають параметри запиту `/work?ms=400&fail=0.3`, тому застосунок не треба перезапускати. Кожні 5 с сценарій читає стан alarm і фіксує переходи.

## Запуск

Систему з ЛР-9 треба зупинити, бо вона займає ті самі порти:

```bash
cd ../balancer && docker compose down && cd ../cloudwatch
```

```bash
docker compose up -d --build
docker compose build tools

# 1. alarm і сповіщення
docker compose run --rm tools python scripts/setup_alarms.py

# 2. навантаження (~7 хв)
docker compose run --rm tools python scripts/experiment.py

# 3. показники й графіки -> output/
docker compose run --rm tools python scripts/report.py
```

Результати: `output/metrics.png` (часові ряди й стани alarm), `output/phases.png` (показники за фазами), `output/summary.md`, `output/experiment.json`.

## CloudWatch API через AWS CLI

```bash
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=us-east-1
alias awsl='aws --endpoint-url http://localhost:4566'

awsl cloudwatch list-metrics --namespace FarmAPI --dimensions Name=Service,Value=farm-api \
  --query 'Metrics[].MetricName' --output table

awsl cloudwatch get-metric-statistics --namespace FarmAPI --metric-name Requests \
  --dimensions Name=Service,Value=farm-api --statistics Sum --period 60 \
  --start-time "$(date -u -v-10M +%Y-%m-%dT%H:%M:%SZ)" --end-time "$(date -u +%Y-%m-%dT%H:%M:%SZ)"

awsl cloudwatch describe-alarms --query 'MetricAlarms[].[AlarmName,StateValue,StateReason]' --output table
```

`date -v-10M` — синтаксис macOS; у Linux: `date -u -d '-10 min' +%Y-%m-%dT%H:%M:%SZ`.

## Зупинка

```bash
docker compose down
```
