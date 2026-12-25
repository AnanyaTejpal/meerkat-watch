from pathlib import Path

from app import data, loop, report


def _report(cid):
    client = data.get_client(cid)
    return report.build(client, loop.run_loop(rounds=5, seed=client["loop_seed"]),
                        "October 2026")


def test_report_has_real_protection_and_detection_numbers():
    r = _report("dantika")
    ep = r["email_protection"]
    assert ep["scanned"] == len(data.get_client("dantika")["inbox"])
    assert ep["dangerous"] >= 1
    assert len(ep["attacks_caught"]) == ep["dangerous"] + ep["suspicious"]
    assert all(a["reason"] for a in ep["attacks_caught"])
    dp = r["detection_performance"]
    assert dp["detection_rate"] > dp["baseline_rate"]
    assert dp["false_positive_rate"] <= 15


def test_training_counts_match_the_clients_events():
    r = _report("hisaabdeep")
    events = data.get_client("hisaabdeep")["events"]
    total = sum(len(v) for v in events.values())
    tr = r["training"]
    assert tr["reported"] + tr["fell_for"] <= total
    assert 0 <= tr["avg_human_risk"] <= 100
    assert len(tr["employees"]) == len(data.get_client("hisaabdeep")["employees"])


def test_landing_page_quotes_the_measured_loop_results():
    page = (Path(report.__file__).parent / "static" / "landing.html").read_text("utf-8")
    runs = [loop.run_loop(rounds=5, seed=c["loop_seed"]) for c in data.list_clients()]
    learner = {r["summary"]["learner_detection"] for r in runs}
    baseline = [r["summary"]["baseline_detection"] for r in runs]
    assert {r["summary"]["learner_fp"] for r in runs} == {0}
    assert len(learner) == 1 and f"<b>{learner.pop()}%</b>" in page
    assert f"<b>{min(baseline)}–{max(baseline)}%</b>" in page
    assert f"<b>{runs[0]['total_families']}</b>" in page
