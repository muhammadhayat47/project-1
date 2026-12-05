# Model evaluation: CareerNova AI

This file reports how well the project's models perform, how that was measured, and what the
numbers do **not** show. Every number below was produced by `backend/evaluate_models.py` and can
be reproduced with:

```
cd backend
.venv\Scripts\activate
python evaluate_models.py        # prints the report and writes evaluation_report.md
```

## 1. What is (and is not) a trained model in this project

| Feature | Technique | Trained on data? | Accuracy measured here |
|---|---|---|---|
| AI Job Risk | RandomForest classifier + similarity search (TF-IDF, nearest neighbours) | Yes: 110 jobs (`risk_data.py`) | Yes (section 2) |
| Skill Gap: skill extraction | Regex taxonomy matching with aliases and guards | No (rule-based) | Yes (section 3) |
| Skill Gap: match score | 65% skill coverage + 35% TF-IDF cosine similarity | No (hand-chosen weights) | No |
| Hiring Trends | Straight-line (linear regression) trend of weekly counts of real recorded job postings | Fitted per query | Backtest ready, needs several weeks of recorded data (section 4) |
| Salary Map | Formula: official/survey anchors x growth x currency, not machine learning | No | Not applicable; compare with official figures |
| Career Roadmap | Curated field templates (GPT-4o if a key is set) | No | Not applicable (content, not a predictor) |

Anything described as "AI" in the app that is not in the first rows of this table is rule-based or
curated content, and the app does not claim otherwise.

## 2. AI Job Risk model

**Data.** 110 jobs. Each has five scores between 0 and 1 (routineness, creativity, social,
physical, data-driven), a label (High / Medium / Low automation risk) and a one-sentence task
description. They cover all 65 job titles the app offers plus 45 other occupations. Class counts:
High 23, Medium 34, Low 53.

**Important limitation.** The scores and labels are expert-judgement estimates written by the
project author, consistent in direction with published automation-risk research (for example Frey
and Osborne, 2017) but **not copied from it and not measured**. Accuracy below therefore means
"agreement with these labels", not "correct about the real labour market".

**How it answers.** A job already in the data is scored from its stored scores. A job it has never
seen is compared with every known job (title spelling and the words used to describe the work); its
scores are estimated from the 5 most similar jobs, and the answer averages the RandomForest's view
of those scores with a nearest-neighbour vote. The result reports `basis`, `confidence` and the
`similar_jobs` it used.

**Method.** Leave-one-out: for each of the 110 jobs, train on the other 109, then predict the held
out job. (110 predictions, none of which the model saw during training.)

| Test | Accuracy |
|---|---|
| Baseline: always answer the most common class ("Low") | 48.2% |
| Job's scores known (model alone) | **94.5%** |
| Unseen job, title only | **58.2%** |
| Unseen job, title + description | **70.9%** (optimistic: the description was written by the same author as the data) |

**Does the confidence the app reports mean anything?** Yes. Unseen job, title only:

| Reported confidence | Jobs | Accuracy |
|---|---|---|
| medium (a close known job exists) | 64 | 68.8% |
| low | 27 | 48.1% |
| very low (nothing close) | 19 | 36.8% |

So the app tells the user when its answer is a rough guess, and "very low" answers are shown with a
red warning (and, if the title shares nothing at all with known jobs, only the data's overall
average, never a made-up verdict).

**Weak spot.** For unseen jobs identified by title alone, only 6 of the 23 High-risk jobs were
caught (26%); most were called Medium or Low. Titles often say little about how routine the work
is. Balancing the classes raised this from 4 of 23 (17%) at a small cost in overall accuracy.
Asking the user for a short job description is the best remedy (accuracy rises to about 71%).

**Before and after.** The first version trained on 30 hand-written rows. Measured on that data,
leave-one-out accuracy was 86.7% when the scores were known, but only about 30% (below the 43%
"always Low" baseline) for a job outside the 30 when its scores had to be guessed from title
keywords. These two versions use different data, so compare the ideas, not the exact numbers.

## 3. Skill extraction (Skill Gap)

**Method.** Precision (of the skills it reported, how many were right), recall (of the skills really
in the text, how many it found) and F1, over hand-written test sentences (`evaluation_data.py`).

* **Development set** (37 cases): used while improving the extractor, so its score is optimistic.
* **Held-out set** (30 cases): written after the extractor was finalised and never used to tune it.
  **This is the honest score.**

| Extractor | Set | Precision | Recall | F1 |
|---|---|---|---|---|
| Original (bare skill names only) | development | 94.1% | 67.4% | 78.5% |
| Current (aliases, plurals, guards) | development | 98.9% | 96.8% | 97.9% |
| Original | held-out | 95.9% | 86.4% | 90.9% |
| **Current** | **held-out** | **98.7%** | **93.8%** | **96.2%** |

Improvements made: aliases ("JS", "K8s", "Postgres", "Power-BI"), plurals ("APIs", "dashboards"),
skills split across lines in a pasted resume, no false skills from ordinary text ("R&D", "ready to
go", "go to market"), and no `.js` in Next.js/Vue.js counted as plain JavaScript.

**Known remaining errors (held-out set):** word forms such as "Negotiated" or "Mentored" do not
match "negotiation" or "mentoring"; "project manager" does not count as project management;
"wireframes" is missed; and "PostgreSQL" also adds "SQL", which one test sentence did not expect.

**Caveats.** The test sentences were written by the same person who wrote the extractor and
there are only 67 of them, so treat the scores as indicative. Only the 81 skills in
`app/utils/taxonomy.py` can be detected. The match percentage (65% coverage + 35% text similarity)
uses hand-chosen weights and has not been validated against human judgement of resume fit.

A bug in the text-similarity part was also fixed: with only two documents, standard TF-IDF gave
words appearing in both texts a *lower* weight than words in one, which pushed similar texts apart.
Plain term frequency is used instead.

## 4. Hiring trend forecast

The forecast is a straight line fitted to the weekly count of real job postings recorded in the
database (Remotive, RemoteOK, Arbeitnow). `evaluate_models.py` includes a rolling-origin backtest
that forecasts the next 4 weeks from each cut-off and compares the straight line with two naive
forecasts ("same as last week", "average of the last 4 weeks") using MAE and MAPE. **The backtest
needs at least 8 full weeks and 20 postings for a role, so it has not produced a result yet**; run
it again after the app has recorded data for a couple of months. A forecast that does not beat the
naive rows is not adding value and should be described that way.

Other limits: the boards list only part of the market (mostly remote, tech and business roles),
postings are counted by posting date, and the first weeks of history rely on what the boards still
had open (older, already-expired postings are missing).

## 5. Salary Map

This is a formula, not a model. US figures use official data, 17 further countries use a 2025
developer survey scaled by country, and the rest are estimates marked "low confidence". The range
shown is an assumed band (about +/-25% for surveyed countries, +/-40% for estimates), not measured
percentiles. A fair evaluation is to compare the numbers for several roles with an official source
and report the percentage differences.

## 6. Summary for a report

* The risk model reproduces its (expert-judgement) labels 94.5% of the time when a job's scores are
  known, and 58% to 71% of the time for jobs it has never seen, depending on whether a description
  is given. The majority-class baseline is 48%.
* The reported confidence is informative: close-match estimates were right about 69% of the time,
  far-from-known ones about 37%.
* Skill extraction reaches precision 98.7% and recall 93.8% on a held-out set of 30 hand-written
  cases (original method: 95.9% and 86.4%).
* The labels, test sentences and data are small and author-written. The next step would be a larger,
  independently labelled dataset (for example published occupation-level automation scores or
  annotated resumes) and a backtest of the forecast on months of recorded postings.
