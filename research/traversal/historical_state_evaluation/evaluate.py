"""Offline paired binary one-vs-rest evaluation; no fitting or market IO."""
import json
import sys


def compare(rows):
    """Each row is one frozen episode for ONE class, with two boolean alerts.

    Caller supplies qualified held-out episodes; this function cannot prove
    source provenance, split purging, independence or threshold freezing.
    """
    if not rows:
        raise ValueError("nonempty cohort required")
    ids = set()
    for r in rows:
        if not isinstance(r.get("episode_id"), str) or not r["episode_id"] or r["episode_id"] in ids:
            raise ValueError("unique nonempty episode_id required")
        ids.add(r["episode_id"])
        for key in ("truth", "baseline", "candidate"):
            if type(r.get(key)) is not bool:
                raise ValueError("explicit boolean labels and alerts required; censor separately")
    alerts = {arm: sum(r[arm] for r in rows) for arm in ("baseline", "candidate")}
    if len(set(alerts.values())) != 1:
        raise ValueError("unequal alert coverage")
    positives = sum(r["truth"] for r in rows)
    result = {"n": len(rows), "positives": positives, "alerts": alerts["baseline"],
              "uncertainty": None, "delay": None,
              "limits": ["caller_qualified_cohort", "no_inference_or_calibration"]}
    for arm in alerts:
        tp = sum(r[arm] and r["truth"] for r in rows)
        fp = alerts[arm] - tp
        result[arm] = dict(tp=tp, fp=fp, fn=positives-tp,
                           precision=tp/alerts[arm] if alerts[arm] else None,
                           recall=tp/positives if positives else None)
    result["delta_tp"] = result["candidate"]["tp"] - result["baseline"]["tp"]
    return result


if __name__ == "__main__":
    print(json.dumps(compare(json.load(sys.stdin)), allow_nan=False, indent=2))
