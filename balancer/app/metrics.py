"""Збір метрик запитів і публікація в Amazon CloudWatch (PutMetricData).

Кожен екземпляр накопичує дані у вікні METRICS_FLUSH_SECONDS і після кожного вікна
надсилає в CloudWatch одним викликом PutMetricData. Вікна вирівняні за годинником
(00, 10, 20 ... с) і позначаються часом свого початку, тому дані всіх екземплярів
потрапляють в однакові інтервали:

    Requests     (Count)         кількість оброблених запитів
    Errors       (Count)         кількість відповідей 5xx
    ErrorRate    (Percent)       частка помилок у вікні
    Latency      (Milliseconds)  середній час обробки у вікні
    LatencyMax   (Milliseconds)  найдовший запит у вікні
    LatencySum   (Milliseconds)  сумарний час обробки (для точного середнього за довший інтервал)

Кожна метрика публікується двічі: з виміром Service — для всього сервісу
і з виміром Instance — для окремого екземпляра. Публікація ввімкнена, лише якщо
задано змінну оточення METRICS_NAMESPACE.
"""

import os
import threading
import time
from datetime import UTC, datetime

import boto3

NAMESPACE = os.environ.get("METRICS_NAMESPACE", "")
FLUSH_SECONDS = int(os.environ.get("METRICS_FLUSH_SECONDS", "10"))
SERVICE = "farm-api"


class MetricsBuffer:
    def __init__(self, instance_id):
        self.instance_id = instance_id
        self._lock = threading.Lock()
        self._reset()

    def _reset(self):
        self.count = 0
        self.errors = 0
        self.latency_sum = 0.0
        self.latency_max = 0.0

    def record(self, status, duration_ms):
        with self._lock:
            self.count += 1
            self.errors += int(status >= 500)
            self.latency_sum += duration_ms
            self.latency_max = max(self.latency_max, duration_ms)

    def snapshot(self):
        """Повертає накопичене за вікно і починає нове вікно."""
        with self._lock:
            data = (self.count, self.errors, self.latency_sum, self.latency_max)
            self._reset()
        return data

    def datums(self, timestamp):
        count, errors, latency_sum, latency_max = self.snapshot()
        if count == 0:
            return []  # немає запитів — немає даних (alarm трактує як notBreaching)
        values = [
            ("Requests", count, "Count"),
            ("Errors", errors, "Count"),
            ("ErrorRate", 100.0 * errors / count, "Percent"),
            ("Latency", latency_sum / count, "Milliseconds"),
            ("LatencyMax", latency_max, "Milliseconds"),
            ("LatencySum", latency_sum, "Milliseconds"),
        ]
        dimension_sets = [
            [{"Name": "Service", "Value": SERVICE}],
            [{"Name": "Instance", "Value": self.instance_id}],
        ]
        return [
            {
                "MetricName": name,
                "Dimensions": dims,
                "Timestamp": timestamp,
                "Value": value,
                "Unit": unit,
                "StorageResolution": 1,  # метрика високої роздільності: періоди від 1 с
            }
            for name, value, unit in values
            for dims in dimension_sets
        ]


class CloudWatchPublisher(threading.Thread):
    """Фоновий потік: раз на FLUSH_SECONDS надсилає накопичені метрики в CloudWatch."""

    def __init__(self, buffer, log):
        super().__init__(daemon=True)
        self.buffer = buffer
        self.log = log
        self.client = boto3.client("cloudwatch", endpoint_url=os.environ.get("AWS_ENDPOINT_URL"))

    def run(self):
        while True:
            # чекаємо до межі наступного вікна (кратної FLUSH_SECONDS)
            boundary = (int(time.time()) // FLUSH_SECONDS + 1) * FLUSH_SECONDS
            time.sleep(max(0.0, boundary - time.time()))
            self.flush(datetime.fromtimestamp(boundary - FLUSH_SECONDS, UTC))

    def flush(self, window_start):
        datums = self.buffer.datums(window_start)
        if not datums:
            return
        try:
            self.client.put_metric_data(Namespace=NAMESPACE, MetricData=datums)
        except Exception as err:  # noqa: BLE001 — збій моніторингу не має зупиняти сервіс
            self.log(event="put_metric_data_failed", error=str(err))


def start(instance_id, log):
    """Повертає буфер метрик; якщо METRICS_NAMESPACE не задано, публікація вимкнена."""
    buffer = MetricsBuffer(instance_id)
    if NAMESPACE:
        CloudWatchPublisher(buffer, log).start()
        log(event="metrics_enabled", namespace=NAMESPACE, flush_seconds=FLUSH_SECONDS)
    return buffer
