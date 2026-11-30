"""Читає метрики з CloudWatch, рахує показники і будує графіки.

    docker compose run --rm tools python scripts/report.py

* GetMetricData — часові ряди з кроком 10 с для графіків;
* GetMetricStatistics — підсумки за кожну фазу експерименту:
  кількість запитів, запитів/с, частка помилок, середній час відповіді.

Результат: output/metrics.png, output/phases.png, output/summary.md, output/summary.json.
"""

from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from common import (  # noqa: E402
    ALARMS, EXPERIMENT_FILE, INSTANCES, NAMESPACE, OUTPUT_DIR, SERVICE, SERVICE_DIMENSIONS,
    client, load_json, parse_time, save_json,
)

STEP = 10  # с, крок часових рядів
SHORT_LABELS = {"baseline": "звичайне", "peak": "пікове", "errors": "помилки",
                "slow": "затримка", "recovery": "відновлення"}
PHASE_COLORS = ["#e8f1fb", "#fdf0dc", "#fbe3e3", "#efe6f7", "#e6f4ea"]


# ---------- GetMetricData: часові ряди ----------

def query(query_id, metric, stat, dimensions):
    return {
        "Id": query_id,
        "MetricStat": {
            "Metric": {"Namespace": NAMESPACE, "MetricName": metric, "Dimensions": dimensions},
            "Period": STEP,
            "Stat": stat,
        },
        "ReturnData": True,
    }


def build_queries():
    queries = [
        query("requests", "Requests", "Sum", SERVICE_DIMENSIONS),
        query("errors", "Errors", "Sum", SERVICE_DIMENSIONS),
        query("latency_sum", "LatencySum", "Sum", SERVICE_DIMENSIONS),
        query("latency_max", "LatencyMax", "Maximum", SERVICE_DIMENSIONS),
    ]
    for instance in INSTANCES:
        dims = [{"Name": "Instance", "Value": instance}]
        queries.append(query(f"requests_{instance}", "Requests", "Sum", dims))
    return queries


def get_series(start, end):
    """{id запиту: {мітка часу: значення}} з GetMetricData (з урахуванням пагінації)."""
    cloudwatch = client("cloudwatch")
    series = defaultdict(dict)
    kwargs = {"MetricDataQueries": build_queries(), "StartTime": start, "EndTime": end}
    while True:
        page = cloudwatch.get_metric_data(**kwargs)
        for result in page["MetricDataResults"]:
            for ts, value in zip(result["Timestamps"], result["Values"], strict=True):
                series[result["Id"]][ts] = value
        if not page.get("NextToken"):
            return series
        kwargs["NextToken"] = page["NextToken"]


def to_timeline(series, start, end):
    """Вирівнює ряди за кроком STEP від початку експерименту; повертає секунди і значення."""
    bins = int((end - start).total_seconds() // STEP)
    grid = {key: [0.0] * bins for key in series}
    for key, points in series.items():
        for ts, value in points.items():
            index = int((ts - start).total_seconds() // STEP)
            if 0 <= index < bins:
                grid[key][index] += value
    return [i * STEP for i in range(bins)], grid


def derived(grid):
    """Запитів/с, частка помилок (%) і середній час відповіді (мс) для кожного кроку."""
    rps, error_rate, latency = [], [], []
    for req, err, lat in zip(grid.get("requests", []), grid.get("errors", []),
                             grid.get("latency_sum", []), strict=False):
        rps.append(req / STEP)
        error_rate.append(100 * err / req if req else None)
        latency.append(lat / req if req else None)
    return rps, error_rate, latency


# ---------- GetMetricStatistics: підсумки фаз ----------

def statistic_sum(cloudwatch, metric, start, end):
    datapoints = cloudwatch.get_metric_statistics(
        Namespace=NAMESPACE, MetricName=metric, Dimensions=SERVICE_DIMENSIONS,
        StartTime=start, EndTime=end, Period=STEP, Statistics=["Sum"],
    )["Datapoints"]
    return sum(point["Sum"] for point in datapoints)


def phase_summary(phase):
    cloudwatch = client("cloudwatch")
    # межі фаз і вікна метрик вирівняні на 10 с, тому інтервал фази збігається з вікнами
    start, end = parse_time(phase["start"]), parse_time(phase["end"])
    requests = statistic_sum(cloudwatch, "Requests", start, end)
    errors = statistic_sum(cloudwatch, "Errors", start, end)
    latency_sum = statistic_sum(cloudwatch, "LatencySum", start, end)
    seconds = (end - start).total_seconds()
    return {
        "name": phase["name"],
        "phase": phase["label"],
        "requests": int(requests),
        "rps": round(requests / seconds, 1) if seconds else 0,
        "error_rate": round(100 * errors / requests, 1) if requests else 0,
        "avg_latency_ms": round(latency_sum / requests, 1) if requests else 0,
    }


# ---------- Графіки ----------

def shade_phases(axes, phases, start):
    for color, phase in zip(PHASE_COLORS, phases, strict=False):
        left = (parse_time(phase["start"]) - start).total_seconds()
        right = (parse_time(phase["end"]) - start).total_seconds()
        for ax in axes:
            ax.axvspan(left, right, color=color, zorder=0)
        axes[0].text((left + right) / 2, 1.02, phase["label"], transform=axes[0].get_xaxis_transform(),
                     ha="center", va="bottom", fontsize=8)


STATE_COLORS = {"OK": "#2e8b57", "ALARM": "#d62728", "INSUFFICIENT_DATA": "#aaaaaa"}


def alarm_segments(samples, name, start):
    """[(початок, тривалість, стан)] для одного alarm за результатами опитування."""
    points = [((parse_time(s["time"]) - start).total_seconds(), s["state"]) for s in samples if s["alarm"] == name]
    return [(t, next_t - t, state) for (t, state), (next_t, _) in zip(points, points[1:], strict=False)]


def alarm_lines(ax, samples, start):
    for row, alarm in enumerate(ALARMS):
        segments = alarm_segments(samples, alarm["AlarmName"], start)
        ax.broken_barh([(t, d) for t, d, _ in segments], (row - 0.3, 0.6),
                       facecolors=[STATE_COLORS.get(state, "#aaa") for _, _, state in segments])
    ax.set_yticks(range(len(ALARMS)), [a["AlarmName"] for a in ALARMS], fontsize=8)
    ax.set_ylim(-0.6, len(ALARMS) - 0.4)
    handles = [plt.Rectangle((0, 0), 1, 1, color=color) for color in STATE_COLORS.values()]
    ax.legend(handles, STATE_COLORS.keys(), loc="upper right", fontsize=8, ncol=3, frameon=False,
              bbox_to_anchor=(1, 1.25))


def plot_timeline(experiment, seconds, grid, path):
    start = parse_time(experiment["start"])
    rps, error_rate, latency = derived(grid)
    fig, axes = plt.subplots(4, 1, figsize=(12, 11), sharex=True, dpi=150)
    shade_phases(axes, experiment["phases"], start)

    axes[0].step(seconds, rps, where="post", lw=2, color="#1f4e8c", label="усього")
    for instance, style in zip(INSTANCES, ["--", "-.", ":"], strict=True):
        values = [v / STEP for v in grid.get(f"requests_{instance}", [0] * len(seconds))]
        axes[0].step(seconds, values, where="post", lw=1.2, ls=style, label=instance)
    axes[0].set_ylabel("запитів/с")
    axes[0].legend(loc="upper right", fontsize=8, ncol=4, frameon=False)

    axes[1].step(seconds, error_rate, where="post", lw=2, color="#c0392b")
    axes[1].axhline(ALARMS[0]["Threshold"], color="#c0392b", ls=":", label="поріг alarm 10 %")
    axes[1].set_ylabel("частка помилок, %")
    axes[1].legend(loc="upper right", fontsize=8, frameon=False)

    axes[2].step(seconds, latency, where="post", lw=2, color="#7d3c98", label="середній")
    axes[2].step(seconds, [v or None for v in grid.get("latency_max", [])], where="post", lw=1, color="#999",
                 label="максимальний")
    axes[2].axhline(ALARMS[1]["Threshold"], color="#7d3c98", ls=":", label="поріг alarm 250 мс")
    axes[2].set_ylabel("час відповіді, мс")
    axes[2].legend(loc="upper right", fontsize=8, frameon=False)

    alarm_lines(axes[3], experiment["alarm_samples"], start)
    axes[3].set_xlabel("час від початку експерименту, с")
    for ax in axes:
        ax.grid(alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)


def plot_phases(summary, path):
    labels = [SHORT_LABELS.get(row["name"], row["name"]) for row in summary]
    charts = [("rps", "запитів/с", "#1f4e8c"), ("error_rate", "частка помилок, %", "#c0392b"),
              ("avg_latency_ms", "середній час відповіді, мс", "#7d3c98")]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), dpi=150)
    for ax, (key, title, color) in zip(axes, charts, strict=True):
        values = [row[key] for row in summary]
        bars = ax.bar(labels, values, color=color)
        ax.bar_label(bars, fmt="%g", fontsize=8)
        ax.set_title(title, fontsize=10)
        ax.tick_params(axis="x", labelsize=8)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)


# ---------- Звіт ----------

def write_summary(summary, experiment):
    lines = ["| Фаза | Запитів | Запитів/с | Частка помилок, % | Середній час, мс |",
             "| --- | ---: | ---: | ---: | ---: |"]
    lines += [f"| {r['phase']} | {r['requests']} | {r['rps']} | {r['error_rate']} | {r['avg_latency_ms']} |"
              for r in summary]
    lines += ["", "Переходи alarm:"]
    lines += [f"- {t['time']}: {t['alarm']} {t['from']} -> {t['to']}" for t in experiment["alarm_transitions"]]
    lines += ["", f"Сповіщень SNS отримано: {len(experiment['notifications'])}"]
    text = "\n".join(lines)
    (OUTPUT_DIR / "summary.md").write_text(text + "\n", encoding="utf-8")
    save_json(OUTPUT_DIR / "summary.json", {"service": SERVICE, "phases": summary})
    print(text)


def main():
    experiment = load_json(EXPERIMENT_FILE)
    start = parse_time(experiment["start"])
    end = parse_time(experiment["end"])
    seconds, grid = to_timeline(get_series(start, end), start, end)
    summary = [phase_summary(phase) for phase in experiment["phases"]]
    plot_timeline(experiment, seconds, grid, OUTPUT_DIR / "metrics.png")
    plot_phases(summary, OUTPUT_DIR / "phases.png")
    write_summary(summary, experiment)
    print(f"\nГрафіки: {OUTPUT_DIR / 'metrics.png'}, {OUTPUT_DIR / 'phases.png'}")


if __name__ == "__main__":
    main()
