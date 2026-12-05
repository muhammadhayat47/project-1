"""Measure how good the project's models actually are.

Run from the backend folder with the virtual environment active:

    python evaluate_models.py            # prints a report and writes evaluation_report.md

What is measured
  1. AI Job Risk model      leave-one-out accuracy on the 110-job dataset (risk_data.py)
  2. Skill extraction       precision / recall / F1 on hand-written cases (evaluation_data.py)
  3. Hiring forecast        rolling backtest on REAL recorded job postings (needs several weeks of
                            recorded data; says so when there is not enough yet)

Read the numbers with their limits in mind (see EVALUATION.md): the risk labels and the skill
cases were written by the project author, so they measure agreement with those, not truth.
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from datetime import datetime

import numpy as np

from evaluation_data import SKILL_CASES, SKILL_HOLDOUT_CASES

CLASSES = ["High", "Medium", "Low"]


# ---------------------------------------------------------------------------------------------
# 1. AI Job Risk
# ---------------------------------------------------------------------------------------------
def evaluate_risk() -> list[str]:
    from app.services.risk_data import FEATURES, risk_rows
    from app.services.risk_service import RiskModel

    rows = risk_rows()
    n = len(rows)
    truth, known_pred, title_pred, desc_pred = [], [], [], []
    title_conf, desc_conf = [], []

    for i, held_out in enumerate(rows):
        model = RiskModel([r for j, r in enumerate(rows) if j != i])  # never sees the held-out job
        truth.append(held_out["risk"])
        scores = [[held_out[f] for f in FEATURES]]
        known_pred.append(str(model.clf.predict(scores)[0]))
        by_title = model.predict(held_out["title"])
        by_desc = model.predict(held_out["title"], held_out["description"])
        title_pred.append(by_title["risk_level"]); title_conf.append(by_title["confidence"])
        desc_pred.append(by_desc["risk_level"]); desc_conf.append(by_desc["confidence"])

    def acc(pred, sel=None):
        idx = range(n) if sel is None else sel
        idx = list(idx)
        return 100 * sum(truth[k] == pred[k] for k in idx) / len(idx) if idx else float("nan")

    majority = Counter(truth).most_common(1)[0]
    out = ["## 1. AI Job Risk model (leave-one-out, %d jobs)" % n, ""]
    out += [f"- Class counts: {dict(Counter(truth))}",
            f"- Baseline, always answer '{majority[0]}': {100 * majority[1] / n:.1f}%",
            f"- **Job's scores known (model alone): {acc(known_pred):.1f}%**",
            f"- **Unseen job, title only: {acc(title_pred):.1f}%**",
            f"- **Unseen job, title + description: {acc(desc_pred):.1f}%**  (description written by the same author as the data, so optimistic)",
            ""]
    out.append("Accuracy of the title-only estimate by the confidence the app reports:")
    out.append("")
    out.append("| confidence | jobs | accuracy |")
    out.append("|---|---|---|")
    for level in ("medium", "low", "very_low"):
        sel = [k for k in range(n) if title_conf[k] == level]
        if sel:
            out.append(f"| {level} | {len(sel)} | {acc(title_pred, sel):.1f}% |")
    out.append("")
    out.append("Confusion matrix, title-only (rows = true, columns = predicted):")
    out.append("")
    out.append("| true \\ predicted | " + " | ".join(CLASSES) + " |")
    out.append("|---|" + "---|" * len(CLASSES))
    for t in CLASSES:
        out.append(f"| {t} | " + " | ".join(str(sum(1 for k in range(n) if truth[k] == t and title_pred[k] == p)) for p in CLASSES) + " |")
    out.append("")
    return out


# ---------------------------------------------------------------------------------------------
# 2. Skill extraction
# ---------------------------------------------------------------------------------------------
def _baseline_extract(text: str) -> set[str]:
    """The original method: the bare skill name with word boundaries, nothing else."""
    from app.utils.taxonomy import SKILLS_TAXONOMY

    text_l = text.lower()
    return {s for s in SKILLS_TAXONOMY
            if re.search(r"(?<![a-zA-Z0-9])" + re.escape(s.lower()) + r"(?![a-zA-Z0-9])", text_l)}


def _prf(extract, cases=None) -> tuple[float, float, float, list[str]]:
    tp = fp = fn = 0
    mistakes = []
    for text, expected in (SKILL_CASES if cases is None else cases):
        found = extract(text)
        tp += len(found & expected); fp += len(found - expected); fn += len(expected - found)
        if found != expected:
            mistakes.append(f"`{text[:60]!r}` missed {sorted(expected - found)} wrongly added {sorted(found - expected)}")
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1, mistakes


def evaluate_skills() -> list[str]:
    from app.services.skill_matcher import extract_skills

    out = [f"## 2. Skill extraction ({len(SKILL_CASES)} development cases, {len(SKILL_HOLDOUT_CASES)} held-out cases)", ""]
    out += ["The held-out set was written after the aliases were finalised and never used to tune them, so it is the honest score; "
            "the development set is optimistic because the aliases were adjusted after seeing its failures.", ""]
    out += ["| method | set | precision | recall | F1 |", "|---|---|---|---|---|"]
    methods = (("original (bare names only)", _baseline_extract), ("current (aliases, plurals, guards)", extract_skills))
    for set_name, cases in (("development", SKILL_CASES), ("held-out", SKILL_HOLDOUT_CASES)):
        for name, fn in methods:
            p, r, f, _ = _prf(fn, cases)
            out.append(f"| {name} | {set_name} | {100 * p:.1f}% | {100 * r:.1f}% | {100 * f:.1f}% |")
    out += ["", "Held-out cases the current extractor still gets wrong:", ""]
    for m in _prf(extract_skills, SKILL_HOLDOUT_CASES)[3]:
        out.append(f"- {m}")
    out.append("")
    return out


# ---------------------------------------------------------------------------------------------
# 3. Hiring forecast backtest
# ---------------------------------------------------------------------------------------------
def backtest(values: list[float], min_train: int = 4, horizon: int = 4) -> dict | None:
    """Rolling-origin backtest of the straight-line forecast used by the app.

    For every cut-off with at least `min_train` weeks behind it and `horizon` weeks after it,
    forecast the next `horizon` weeks and compare with what really happened. The same is done
    for two naive forecasts the line has to beat: 'next weeks equal last week' and 'next weeks
    equal the average of the last 4 weeks'. Returns MAE (average miss, in postings per week) and
    MAPE for each, or None if the series is too short."""
    from sklearn.linear_model import LinearRegression

    v = np.array(values, dtype=float)
    errors = {"straight-line trend (the app)": [], "naive: last week": [], "naive: last-4-week average": []}
    pct = {k: [] for k in errors}
    for cut in range(min_train, len(v) - horizon + 1):
        train, actual = v[:cut], v[cut:cut + horizon]
        t = np.arange(cut).reshape(-1, 1)
        line = LinearRegression().fit(t, train).predict(np.arange(cut, cut + horizon).reshape(-1, 1)).clip(min=0)
        preds = {
            "straight-line trend (the app)": line,
            "naive: last week": np.full(horizon, train[-1]),
            "naive: last-4-week average": np.full(horizon, train[-4:].mean()),
        }
        for name, p in preds.items():
            errors[name].append(np.abs(p - actual))
            pct[name].append(np.abs(p - actual) / np.maximum(actual, 1.0))
    if not errors["naive: last week"]:
        return None
    return {name: {"mae": float(np.concatenate(errs).mean()), "mape": float(100 * np.concatenate(pct[name]).mean())}
            for name, errs in errors.items()}


def evaluate_forecast() -> list[str]:
    out = ["## 3. Hiring forecast backtest (real recorded postings)", ""]
    try:
        from app.database import SessionLocal
        from app.services import posting_log
        from app.utils.taxonomy import JOB_TITLES
    except Exception as exc:  # noqa: BLE001
        return out + [f"Not run: could not load the app ({exc.__class__.__name__}).", ""]

    db = SessionLocal()
    try:
        series = {}
        for role in JOB_TITLES:
            weeks = posting_log.weekly_history(db, role, None)["weeks"]
            values = [count for _, count in weeks]
            if len(values) >= 8 and sum(values) >= 20:  # 4 weeks to learn from + 4 to test on
                series[role] = values
    finally:
        db.close()

    if not series:
        return out + ["Not enough real data yet: the backtest needs a role with at least 8 full weeks and 20 recorded postings. "
                      "Use the app for a few weeks (it records real postings whenever Hiring Trends or Copilot is opened) and run this again.", ""]

    totals: dict[str, list[tuple[float, float]]] = {}
    for values in series.values():
        result = backtest(values)
        if result:
            for name, m in result.items():
                totals.setdefault(name, []).append((m["mae"], m["mape"]))
    out += [f"Roles with enough data: {len(series)}", "", "| forecast | average miss (postings/week) | MAPE |", "|---|---|---|"]
    for name, pairs in totals.items():
        out.append(f"| {name} | {np.mean([p[0] for p in pairs]):.2f} | {np.mean([p[1] for p in pairs]):.0f}% |")
    out += ["", "A forecast is only useful if it beats the naive rows."]
    out.append("")
    return out


def main() -> None:
    sections = [f"# Model evaluation report ({datetime.now():%Y-%m-%d %H:%M})", ""]
    for name, fn in (("risk", evaluate_risk), ("skills", evaluate_skills), ("forecast", evaluate_forecast)):
        try:
            sections += fn()
        except Exception as exc:  # noqa: BLE001 - one failing section must not hide the others
            sections += [f"## {name}: failed", "", f"{exc.__class__.__name__}: {exc}", ""]
    report = "\n".join(sections)
    print(report)
    with open("evaluation_report.md", "w", encoding="utf-8") as fh:
        fh.write(report)
    print("\n(report also saved to evaluation_report.md)")


if __name__ == "__main__":
    sys.exit(main())
