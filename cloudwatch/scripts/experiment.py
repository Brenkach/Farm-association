"""Контрольоване навантаження з кількома сценаріями і спостереженням за alarm.

    docker compose run --rm tools python scripts/experiment.py

Сценарії йдуть один за одним; навантаження подається через nginx на /work.
Паралельно кожні 5 с опитується стан alarm і фіксуються переходи.
Наприкінці з черги SQS зчитуються сповіщення, які надіслали alarm.
Результат: output/experiment.json (час фаз, переходи alarm, сповіщення).

EXPERIMENT_SCALE=0.2 скорочує всі фази (для швидкої перевірки сценарію).
"""

import json
import os
import threading
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta

from common import ALARMS, EXPERIMENT_FILE, QUEUE_NAME, client, now, save_json

TARGET_URL = os.environ.get("TARGET_URL", "http://localhost:8080")
SCALE = float(os.environ.get("EXPERIMENT_SCALE", "1"))
POLL_SECONDS = 5

STEP = 10  # с: межі фаз вирівняні на вікна публікації метрик (METRICS_FLUSH_SECONDS)

# name, опис, тривалість (с), паралельних клієнтів, пауза клієнта (с), обробка (мс), частка помилок
PHASES = [
    ("baseline", "Звичайне навантаження", 80, 4, 0.1, 20, 0.0),
    ("peak", "Пікове навантаження", 80, 12, 0.0, 20, 0.0),
    ("errors", "Підвищена кількість помилок", 80, 4, 0.1, 20, 0.3),
    ("slow", "Підвищена затримка", 80, 4, 0.1, 400, 0.0),
    ("recovery", "Відновлення", 90, 4, 0.1, 20, 0.0),
]


class Counters:
    def __init__(self):
        self.lock = threading.Lock()
        self.sent = 0
        self.errors = 0

    def add(self, failed):
        with self.lock:
            self.sent += 1
            self.errors += int(failed)


def send(url):
    """True, якщо запит завершився помилкою (5xx або збій з'єднання)."""
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            resp.read()
            return False
    except urllib.error.HTTPError as err:
        return err.code >= 500
    except OSError:
        return True


def phase_seconds(seconds):
    """Тривалість фази, кратна STEP (з урахуванням EXPERIMENT_SCALE)."""
    return max(STEP, round(seconds * SCALE / STEP) * STEP)


def wait_until(moment):
    time.sleep(max(0.0, moment.timestamp() - time.time()))


def run_phase(phase, counters, stop_at):
    _, _, _, workers, pause, work_ms, fail = phase
    url = f"{TARGET_URL}/work?ms={work_ms}&fail={fail}"

    def worker():
        while time.time() < stop_at.timestamp():
            counters.add(send(url))
            time.sleep(pause)

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(workers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


class AlarmWatcher(threading.Thread):
    """Кожні POLL_SECONDS читає стан alarm і записує переходи між станами."""

    def __init__(self):
        super().__init__(daemon=True)
        self.cloudwatch = client("cloudwatch")
        self.names = [a["AlarmName"] for a in ALARMS]
        self.states = {}
        self.samples = []
        self.transitions = []
        self.running = True

    def poll(self):
        alarms = self.cloudwatch.describe_alarms(AlarmNames=self.names)["MetricAlarms"]
        moment = now().isoformat()
        for alarm in alarms:
            name, state = alarm["AlarmName"], alarm["StateValue"]
            self.samples.append({"time": moment, "alarm": name, "state": state})
            if self.states.get(name) != state:
                self.transitions.append({"time": moment, "alarm": name, "from": self.states.get(name),
                                         "to": state, "reason": alarm.get("StateReason", "")})
                print(f"    [alarm] {name}: {self.states.get(name)} -> {state}", flush=True)
                self.states[name] = state

    def run(self):
        while self.running:
            self.poll()
            time.sleep(POLL_SECONDS)


def read_notifications():
    """Сповіщення, які alarm надіслали через SNS у чергу SQS."""
    sqs = client("sqs")
    queue_url = sqs.get_queue_url(QueueName=QUEUE_NAME)["QueueUrl"]
    notifications = []
    while True:
        messages = sqs.receive_message(QueueUrl=queue_url, MaxNumberOfMessages=10,
                                       WaitTimeSeconds=1).get("Messages", [])
        if not messages:
            return notifications
        for message in messages:
            body = json.loads(message["Body"])
            notifications.append({key: body.get(key) for key in
                                  ("AlarmName", "OldStateValue", "NewStateValue", "StateChangeTime", "NewStateReason")})
            sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=message["ReceiptHandle"])


def main():
    read_notifications()  # очищення черги від попередніх запусків
    watcher = AlarmWatcher()
    watcher.start()
    counters = Counters()
    # старт на межі 10-секундного вікна метрик
    started = datetime.fromtimestamp((int(time.time()) // STEP + 1) * STEP, UTC)
    wait_until(started)
    phases = []
    phase_start = started

    for phase in PHASES:
        name, label, seconds, workers, pause, work_ms, fail = phase
        phase_end = phase_start + timedelta(seconds=phase_seconds(seconds))
        print(f"\n=== {label}: {phase_seconds(seconds)} с, клієнтів {workers}, обробка {work_ms} мс, "
              f"помилки {fail:.0%} ===", flush=True)
        sent_before, errors_before = counters.sent, counters.errors
        run_phase(phase, counters, phase_end)
        wait_until(phase_end)
        phases.append({
            "name": name, "label": label, "start": phase_start.isoformat(), "end": phase_end.isoformat(),
            "workers": workers, "pause_s": pause, "work_ms": work_ms, "fail_rate": fail,
            "client_requests": counters.sent - sent_before, "client_errors": counters.errors - errors_before,
        })
        print(f"    надіслано {counters.sent - sent_before}, помилок {counters.errors - errors_before}", flush=True)
        phase_start = phase_end

    time.sleep(STEP + POLL_SECONDS)  # останнє вікно метрик встигає опублікуватися
    watcher.running = False
    watcher.poll()
    result = {
        "start": started.isoformat(), "end": phase_end.isoformat(), "target": TARGET_URL, "phases": phases,
        "alarm_samples": watcher.samples, "alarm_transitions": watcher.transitions,
        "notifications": read_notifications(),
    }
    save_json(EXPERIMENT_FILE, result)
    print(f"\nПереходів alarm: {len(watcher.transitions)}, сповіщень SNS: {len(result['notifications'])}")
    print(f"Результат: {EXPERIMENT_FILE}")


if __name__ == "__main__":
    main()
