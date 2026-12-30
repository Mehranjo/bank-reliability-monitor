# Bank Reliability Monitor

![Sample metrics](preview.svg)


**How can a payment service show zero errors while traffic disappears?**

An offline Python and SQLite case study in monitoring payment and contract creation APIs. The example uses fictional providers and 3,520 generated requests. No credentials, network access or packages required.

## Try it in one minute

Open [dashboard.html](dashboard.html) locally after downloading the repository, or regenerate it with Python 3.10+ from the repository root.

~~~sh
python monitor.py
python -m unittest -v
~~~

## Incident review

| Provider / API | UTC window, end excluded | Observation | First investigation |
|---|---|---|---|
| Atlas / Payment | 09:15â€“09:23 | Eight silent minutes despite 0% failures | Compare upstream volume with log ingestion before declaring downtime |
| Birch / Contract | 09:30â€“09:40 | 73 of 600 hourly requests failed (12.2%) | Separate 16 HTTP 400 responses for payload review from 57 HTTP 503 responses for availability checks |
| Cedar / Payment | 09:52â€“10:00 | Hourly p95 reached 1,292 ms with zero errors | Compare downstream timings with the client timeout budget |

## How the metrics work

[monitor.py](monitor.py) generates a repeatable hour of traffic and loads it into an in-memory database. [metrics.sql](metrics.sql) builds a 60-minute calendar for every observed provider and API pair. A left join keeps empty minutes visible. The Python renderer turns the result into a standalone HTML report.

- Failure rate counts HTTP status codes of 400 or above divided by recorded requests. Missing minutes contribute no requests.
- Hourly p95 uses nearest rank across all recorded latencies, including errors.
- Each minute gets one label in priority order. No traffic comes first, then at least 10% failures, then mean latency above 800 ms. Remaining minutes are healthy under these demo thresholds.

## Scope and trade-offs

This is a synthetic reconstruction of monitoring workflows. It contains no production integration or customer data. A pair absent for the entire hour cannot be discovered from events alone. A live deployment would need a service inventory, traffic baselines, ingestion checks and service-specific thresholds. The report makes no automatic routing changes.


## Data flow

~~~mermaid
flowchart LR
    A[Events] --> B[Minute calendar] --> C[Metrics] --> D[HTML report]
~~~
