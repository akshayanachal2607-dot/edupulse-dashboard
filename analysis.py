# analysis.py - average, risk score, reason tags, recovery target
import math
import pandas as pd
from config import (ATTENDANCE_MIN, AVERAGE_MIN, DECLINE_DROP, WEIGHTS,
                    ATT_SAFE, AVG_SAFE, TREND_MAX_DROP, HIGH_SCORE)
from validation import TEST_COLUMNS


def _reasons(row, attendance_min, average_min, decline_drop):
    """Student ethukku flag aachu nu text list ah return pannum."""
    tags = []
    if row["low_attendance"]:
        tags.append(f"Attendance {row['attendance_pct']:.0f}% (below {attendance_min}%)")
    if row["low_average"]:
        tags.append(f"Average {row['average']:.1f} (below {average_min})")
    if row["sharp_decline"]:
        tags.append(f"Scores dropped {row['trend_drop']:.0f} marks over last 3 tests")
    return "; ".join(tags) if tags else "-"


def _recovery(row, average_min):
    """Average low ah irundha, next test la evlo marks venum nu solum."""
    if not row["low_average"]:
        return "-"
    total_needed = average_min * (len(TEST_COLUMNS) + 1)
    need = max(0, math.ceil(total_needed - row[TEST_COLUMNS].sum()))
    if need > 100:
        return "Not reachable in one test"
    return f"Score {need}+ in next test to reach average {average_min}"


def analyze(df, attendance_min=ATTENDANCE_MIN, average_min=AVERAGE_MIN,
            decline_drop=DECLINE_DROP):
    """Clean DataFrame eduthu metrics, risk score, flags ellam add pannum."""
    out = df.copy()

    out["average"] = out[TEST_COLUMNS].mean(axis=1).round(2)

    # Rule flags
    out["low_attendance"] = out["attendance_pct"] < attendance_min
    out["low_average"] = out["average"] < average_min
    out["declining"] = (out["test2"] > out["test3"]) & (out["test3"] > out["test4"])
    out["trend_drop"] = out["test2"] - out["test4"]
    out["sharp_decline"] = out["declining"] & (out["trend_drop"] > decline_drop)

    out["rules_hit"] = (out["low_attendance"].astype(int)
                        + out["low_average"].astype(int)
                        + out["sharp_decline"].astype(int))
    out["at_risk"] = out["rules_hit"] > 0

    # Risk score (0-100): ranking ku. Weights config.py la irukku
    att_risk = ((ATT_SAFE - out["attendance_pct"]) / (ATT_SAFE - 50) * 100).clip(0, 100)
    avg_risk = ((AVG_SAFE - out["average"]) / (AVG_SAFE - 20) * 100).clip(0, 100)
    trend_risk = (out["trend_drop"].where(out["declining"], 0)
                  / TREND_MAX_DROP * 100).clip(0, 100)
    out["risk_score"] = (WEIGHTS["attendance"] * att_risk
                         + WEIGHTS["average"] * avg_risk
                         + WEIGHTS["trend"] * trend_risk).round(1)

    # Risk level: rules + score
    def level(row):
        if row["rules_hit"] >= 2 or row["risk_score"] >= HIGH_SCORE:
            return "High"
        if row["rules_hit"] == 1:
            return "Medium"
        return "Low"
    out["risk_level"] = out.apply(level, axis=1)

    out["reasons"] = out.apply(_reasons, axis=1,
                               args=(attendance_min, average_min, decline_drop))
    out["recovery_target"] = out.apply(_recovery, axis=1, args=(average_min,))
    return out


def summarize(analyzed):
    """Dashboard top la kaatura numbers."""
    return {
        "total_students": len(analyzed),
        "class_average": round(float(analyzed["average"].mean()), 1) if len(analyzed) else 0,
        "at_risk_count": int(analyzed["at_risk"].sum()),
        "high_risk_count": int((analyzed["risk_level"] == "High").sum()),
    }