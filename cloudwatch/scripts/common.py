"""Спільні налаштування сценаріїв: клієнти AWS, імена метрик, alarm і сповіщень."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path

import boto3

NAMESPACE = "FarmAPI"
SERVICE = "farm-api"
INSTANCES = ["app1", "app2", "app3"]
SERVICE_DIMENSIONS = [{"Name": "Service", "Value": SERVICE}]

TOPIC_NAME = "farm-api-alarms"
QUEUE_NAME = "farm-api-alarm-notifications"

ALARM_PERIOD = 30  # с: alarm оцінює середнє значення за 30-секундний період

ALARMS = [
    {
        "AlarmName": "farm-api-high-error-rate",
        "AlarmDescription": "Частка відповідей 5xx перевищує 10 %",
        "MetricName": "ErrorRate",
        "Statistic": "Average",
        "Threshold": 10.0,
        "Unit": "Percent",
    },
    {
        "AlarmName": "farm-api-high-latency",
        "AlarmDescription": "Середній час обробки запиту перевищує 250 мс",
        "MetricName": "Latency",
        "Statistic": "Average",
        "Threshold": 250.0,
        "Unit": "Milliseconds",
    },
]

OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "output"))
EXPERIMENT_FILE = OUTPUT_DIR / "experiment.json"


def client(service):
    return boto3.client(service, endpoint_url=os.environ.get("AWS_ENDPOINT_URL"))


def now():
    return datetime.now(UTC)


def parse_time(value):
    return datetime.fromisoformat(value)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))
