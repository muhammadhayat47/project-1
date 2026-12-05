"""
AI Job Risk Assessment: how exposed a job is to automation.

How it works
------------
1. A RandomForest classifier (scikit-learn) is trained once, at startup, on risk_data.py:
   110 jobs, each with five 0-1 scores (routineness, creativity, social, physical,
   data_driven) and a High / Medium / Low label.
2. A job the app already knows (its title is in that data) is scored from its stored scores.
3. A job it has never seen is handled by SIMILARITY: its title (and the description, if the user
   gives one) is compared with every known job using TF-IDF, the five scores are estimated as the
   similarity-weighted average of the 5 most similar known jobs, and the answer averages the
   RandomForest's opinion of those estimated scores with a nearest-neighbour vote.
4. The answer says which of these happened (`basis`), how much to trust it (`confidence`, from
   how similar the closest known job is) and which known jobs it leaned on (`similar_jobs`).

Measured accuracy (leave-one-out on the 110 rows, see backend/evaluate_models.py and
EVALUATION.md): about 94% when a job's scores are known, about 58% for an unseen job title
alone and about 71% when a description is also given. Confidence is meaningful: estimates
backed by a close match were right far more often than estimates with no close match. The
labels are expert judgement, not ground truth, so these numbers describe agreement with them.
"""
from __future__ import annotations

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer

from app.services.risk_data import FEATURES, risk_rows

NEIGHBOURS = 5  # how many similar known jobs an estimate is built from
MAX_DESCRIPTION_CHARS = 4000

# How similar the closest known job is -> how far to trust an estimate. The cut-offs come from
# the leave-one-out test: at >= 0.35 the estimate was right about 3 times in 4; below 0.15 it was
# no better than guessing.
SIMILARITY_MEDIUM = 0.35
SIMILARITY_LOW = 0.15
SIMILARITY_NONE = 0.05  # below this the title shares nothing with any known job: no estimate is made


class RiskModel:
    def __init__(self, rows: list[dict] | None = None) -> None:
        # `rows` lets evaluate_models.py train on a subset (leave-one-out) to measure accuracy.
        self.dataset = rows if rows is not None else risk_rows()
        self.titles = [row["title"] for row in self.dataset]
        self.X = np.array([[row[f] for f in FEATURES] for row in self.dataset])
        self.y = np.array([row["risk"] for row in self.dataset])
        self._by_title = {row["title"].lower(): row for row in self.dataset}

        # class_weight="balanced": High-risk jobs are the minority in the data, and a model that
        # under-warns is the worse mistake, so give every class equal weight when fitting.
        self.clf = RandomForestClassifier(n_estimators=300, max_depth=4, random_state=42, class_weight="balanced")
        self.clf.fit(self.X, self.y)
        self.classes_ = [str(c) for c in self.clf.classes_]  # plain str, not numpy.str_

        # Two views of "which known job is this like": spelling of the title (so "Sr. Data Entry
        # Operator" finds "Data Entry Clerk") and the words used to describe the work.
        self._char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit(self.titles)
        self._char_matrix = self._char.transform(self.titles)
        texts = [f"{row['title']} {row['description']}" for row in self.dataset]
        self._word = TfidfVectorizer(stop_words="english", sublinear_tf=True).fit(texts)
        self._word_matrix = self._word.transform(texts)

    def _similarity(self, title: str, description: str | None) -> np.ndarray:
        by_spelling = (self._char.transform([title]) @ self._char_matrix.T).toarray()[0]
        query = f"{title} {(description or '')[:MAX_DESCRIPTION_CHARS]}".strip()
        by_words = (self._word.transform([query]) @ self._word_matrix.T).toarray()[0]
        return (by_spelling + by_words) / 2

    def predict(self, title: str, description: str | None = None) -> dict:
        title = " ".join(title.split())
        known = self._by_title.get(title.lower())

        if known:
            features = {f: known[f] for f in FEATURES}
            proba = self.clf.predict_proba([[features[f] for f in FEATURES]])[0]
            basis, confidence, similar, note = "known_job", "high", [], None
        else:
            sims = self._similarity(title, description)
            nearest = np.argsort(-sims)[:NEIGHBOURS]
            weights = sims[nearest] + 1e-9
            estimated = (self.X[nearest] * weights[:, None]).sum(axis=0) / weights.sum()
            features = {f: round(float(v), 2) for f, v in zip(FEATURES, estimated)}

            forest = self.clf.predict_proba([estimated])[0]
            # neighbour vote, with each class's votes divided by how common that class is in the data
            # (same reason as class_weight above: do not let the biggest class win by default)
            prior = np.array([np.mean(self.y == cls) for cls in self.classes_])
            votes = np.array([weights[self.y[nearest] == cls].sum() for cls in self.classes_]) / prior
            proba = (forest + votes / votes.sum()) / 2

            top = float(sims[nearest[0]])
            confidence = "medium" if top >= SIMILARITY_MEDIUM else "low" if top >= SIMILARITY_LOW else "very_low"
            basis = "estimated"
            similar = [self.titles[j] for j in nearest[:3]]
            if top < SIMILARITY_NONE:
                # Nothing in common with any known job: neighbours would be arbitrary, so do not
                # pretend. Show the overall average of the data and say so.
                proba = np.array([float(np.mean(self.y == cls)) for cls in self.classes_])
                features = {f: round(float(v), 2) for f, v in zip(FEATURES, self.X.mean(axis=0))}
                similar = []
                note = ("We could not match this job title to anything we know, so this is only the overall average of our data, "
                        "not an estimate for this job. Add a description of the work for a real estimate.")
            elif confidence == "medium":
                note = "Estimated from the most similar known jobs. Adding a short description of the work makes it more accurate."
            else:
                note = ("This job is not very similar to any job we know, so treat the result as a rough guess. "
                        "Adding a short description of the work helps.")

        breakdown = {cls: round(float(p) * 100, 1) for cls, p in zip(self.classes_, proba)}
        risk_level = max(breakdown, key=breakdown.get)

        return {
            "job_title": title,
            "risk_level": risk_level,
            "risk_score_pct": breakdown[risk_level],
            "probability_breakdown": breakdown,
            "drivers": self._drivers(features, risk_level),
            "resilience_tips": self._resilience_tips(risk_level, features),
            "basis": basis,
            "confidence": confidence,
            "similar_jobs": similar,
            "note": note,
        }

    @staticmethod
    def _drivers(features: dict[str, float], risk_level: str) -> list[str]:
        drivers = []
        if features["routineness"] > 0.6:
            drivers.append("High share of routine, repeatable tasks")
        if features["data_driven"] > 0.7:
            drivers.append("Heavily structured, data-driven workflow")
        if features["creativity"] > 0.6:
            drivers.append("Strong reliance on original judgment and creativity")
        if features["social"] > 0.7:
            drivers.append("High face-to-face / relationship-driven interaction")
        if features["physical"] > 0.6:
            drivers.append("Hands-on physical or on-site work")
        if not drivers:
            drivers.append("Balanced mix of routine and judgment-based tasks")
        return drivers[:4]

    @staticmethod
    def _resilience_tips(risk_level: str, features: dict[str, float]) -> list[str]:
        tips = []
        if risk_level == "High":
            tips.append("Move toward the judgment-heavy parts of this role — review, exceptions, and stakeholder decisions rather than routine execution.")
            tips.append("Learn to operate the AI tools that automate this work, so you supervise the system rather than compete with it.")
        elif risk_level == "Medium":
            tips.append("Deepen the parts of the job that need context and negotiation — these are the hardest to automate.")
            tips.append("Pick up one adjacent skill (data analysis or a domain AI tool) to move toward the low-risk end of the role.")
        else:
            tips.append("Keep building the creative, strategic, and relationship-driven parts of the role — they compound your advantage.")
            tips.append("Stay fluent in AI tooling for your field so you can direct it rather than be displaced by someone who does.")
        if features["data_driven"] < 0.4:
            tips.append("Add one data or AI-tooling skill — it's the fastest way to raise your leverage in almost any role.")
        return tips[:3]


_risk_model: RiskModel | None = None


def get_risk_model() -> RiskModel:
    global _risk_model
    if _risk_model is None:
        _risk_model = RiskModel()
    return _risk_model
