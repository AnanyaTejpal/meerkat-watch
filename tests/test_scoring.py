import re

from app import data, scoring, simulator


def test_reporting_lowers_risk_below_baseline():
    score = scoring.human_risk([{"action": "reported"}, {"action": "reported"}])
    assert score < scoring.BASELINE
    assert scoring.risk_band(score) == "low"


def test_falling_for_tests_raises_risk():
    score = scoring.human_risk([{"action": "clicked"}, {"action": "entered_data"}])
    assert score > scoring.BASELINE
    assert scoring.risk_band(score) == "high"


def test_score_is_clamped_0_100():
    assert scoring.human_risk([{"action": "entered_data"}] * 20) == 100
    assert scoring.human_risk([{"action": "reported"}] * 20) == 0


def test_simulation_is_labelled_and_synthetic():
    persona = data.KESARWOOD["employees"][1]
    for difficulty in ("easy", "medium", "hard"):
        sim = simulator.generate(persona, difficulty, data.KESARWOOD)
        assert sim["simulation"] is True
        assert "TRAINING SIMULATION" in sim["banner"]
        assert sim["from_addr"].endswith(".example.com")
        for url in re.findall(r"https?://[^\s]+", sim["body"]):
            assert url.startswith("https://training.example.com/")
        assert sim["red_flags"]


def test_simulation_uses_the_clients_own_name():
    client = data.get_client("dantika")
    sim = simulator.generate(client["employees"][1], "medium", client)
    assert sim["from_addr"] == "payroll@dantika-dental-payrol.example.com"
    assert "kesarwood" not in str(sim)


def test_simulation_for_someone_without_a_manager():
    client = data.get_client("dantika")
    boss = client["employees"][0]
    sim = simulator.generate(boss, "hard", client)
    assert sim["body"].startswith("Hi Meera,")
    assert sim["from_name"] in {e["name"] for e in client["employees"][1:]}
