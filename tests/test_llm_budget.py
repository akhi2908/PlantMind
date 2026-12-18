import pytest

from shared.llm_budget import Budget, BudgetExceeded, cost_usd


def test_cost_and_cap(tmp_path):
    usage = {"input_tokens": 1_000_000, "output_tokens": 100_000}
    assert cost_usd("claude-opus-5-5", usage) == pytest.approx(6.0)
    assert cost_usd("claude-opus-5-5", usage, batch=True) == pytest.approx(3.0)

    b = Budget("docgen", cap_usd=10, ledger=tmp_path / "spend.jsonl")
    b.charge("claude-opus-5-5", usage, agent="chief", session_id="s1")
    assert b.spent() == pytest.approx(6.0)
    b.check(estimate_usd=3.9)
    with pytest.raises(BudgetExceeded):
        b.check(estimate_usd=4.1)
    assert Budget("onboarding", 5, ledger=b.ledger).spent() == 0
    line = (tmp_path / "spend.jsonl").read_text().strip()
    assert '"agent": "chief"' in line and '"input_tokens": 1000000' in line
    assert '"session_id": "s1"' in line
