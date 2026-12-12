import pandas as pd

from src.volume_price_score import calculate_volume_price_scores


def test_volume_price_rewards_breakout_with_volume() -> None:
    rows = []
    for day in range(1, 62):
        rows.append(
            {
                "code": "A",
                "trade_date": f"2026-05-{day:02d}",
                "open": 10,
                "high": 10 + day * 0.1,
                "low": 9.8,
                "close": 10 + day * 0.1,
                "amount": 100,
                "pct_chg": 1,
            }
        )
        rows.append(
            {
                "code": "B",
                "trade_date": f"2026-05-{day:02d}",
                "open": 10,
                "high": 10.2,
                "low": 9.8,
                "close": 10,
                "amount": 100,
                "pct_chg": 0,
            }
        )
    rows[-2]["amount"] = 300
    rows[-2]["pct_chg"] = 4
    daily = pd.DataFrame(rows)

    result = calculate_volume_price_scores(daily, "2026-05-61")

    score_a = result[result["code"] == "A"].iloc[0]
    score_b = result[result["code"] == "B"].iloc[0]
    assert score_a["volume_price_score_raw"] > score_b["volume_price_score_raw"]
    assert "突破" in score_a["volume_price_reason"]


def test_suspended_symbol_does_not_block_other_breakouts() -> None:
    dates = pd.bdate_range(end="2026-12-11", periods=20).strftime("%Y-%m-%d")
    daily = pd.DataFrame(
        [
            {
                "code": code,
                "trade_date": day,
                "open": 10.0,
                "high": 10.0,
                "low": 10.0,
                "close": 10.0,
                "amount": amount,
                "pct_chg": 0.0,
            }
            for day in dates
            for code, amount in (("halted", 0.0), ("active", 300.0 if day == dates[-1] else 100.0))
        ]
    )

    scores = calculate_volume_price_scores(daily, dates[-1]).set_index("code")

    assert pd.isna(scores.loc["halted", "amount_ratio"])
    assert "放量突破" not in scores.loc["halted", "volume_price_reason"]
    assert scores["volume_price_score_raw"].between(0, 100).all()
    assert "放量突破" in scores.loc["active", "volume_price_reason"]
