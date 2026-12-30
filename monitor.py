"""Offline payment reliability case study. Python 3.10+."""
import sqlite3
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent


def events():
    rng = Random(42)
    for bank in ("Atlas", "Birch", "Cedar"):
        for service in ("Payment", "Contract"):
            for minute in range(60):
                if bank == "Atlas" and service == "Payment" and 15 <= minute < 23:
                    continue
                for _ in range(10):
                    code = 200
                    latency = rng.randint(70, 260)
                    if bank == "Birch" and service == "Contract" and 30 <= minute < 40:
                        code = rng.choice([200, 400, 503, 503])
                    if bank == "Cedar" and service == "Payment" and minute >= 52:
                        latency += 1100
                    yield bank, service, minute, code, latency


def analyze(rows):
    with sqlite3.connect(":memory:") as db:
        db.executescript((ROOT / "metrics.sql").read_text())
        db.executemany("INSERT INTO calls VALUES (?,?,?,?,?)", rows)
        return db.execute("SELECT * FROM summary ORDER BY bank, service").fetchall()


def report(metrics):
    cards = []
    for bank, service, total, failures, p95, codes, timeline in metrics:
        strip = "".join(f'<i class="{state}" title="09:{m:02} UTC"></i>'
                        for m, state in enumerate(timeline.split(",")))
        cards.append(f"""<article><h2>{bank} / {service}</h2>
        <div>{strip}</div><p>{total} calls &middot; {failures/total:.1%} failed
        &middot; p95 {p95} ms</p>
        <small>{timeline.count('gap')} missing minutes &nbsp; | &nbsp;
        {codes or 'No HTTP errors'}</small></article>""")
    return """<!doctype html><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Payment reliability</title>
    <style>body{background:#0b192c;color:#edf5ff;font:16px system-ui;
    max-width:980px;margin:6vh auto;padding:16px}small,header{color:#afc5de}
    main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:16px}
    article{background:#142942;border:1px solid #26405a;border-radius:15px;padding:20px}
    div{display:flex;gap:2px}i{flex:1;background:#45cfaf;height:32px;border-radius:2px}
    .gap{background:#8294af}.error{background:#ff7979}.slow{background:#ffc65e}
    h2{font-size:18px;margin-top:0}b{padding-right:14px}</style>
    <header>SYNTHETIC DATA / 09:00 – 10:00 UTC</header><h1>Payment reliability</h1>
    <p>Each bar represents one minute. Hover for the time.</p>
    <p><b style="color:#45cfaf">Healthy</b><b style="color:#8294af">No traffic</b>
    <b style="color:#ff7979">Errors</b><b style="color:#ffc65e">Slow</b></p>
    <main>""" + "".join(cards) + "</main>"


if __name__ == "__main__":
    output = ROOT / "dashboard.html"
    output.write_text(report(analyze(events())), encoding="utf-8")
    print(output)
