# Viva preparation: likely questions and honest answers

Answers are short on purpose. Learn the idea behind each one, then check the code it refers to, so
you can explain it in your own words and open the file if asked.

## About the project

**1. What problem does CareerNova AI solve?**
Job seekers have to look at several sites to understand the market. The app puts six things in one
place: hiring trends, salary comparison, a learning roadmap, a skill-gap check against a job ad, an
automation-risk estimate, and matching to real vacancies.

**2. Which parts are machine learning, and which are not?**
Machine learning: the job-risk model (RandomForest plus similarity search) and the straight-line
(linear regression) hiring forecast. Rule-based: skill extraction (regex taxonomy), the match score
(a formula), the salary map (a formula), and the roadmaps (curated content). The README and
`EVALUATION.md` say this openly. Do not call everything "AI".

**3. Is the Auto-Apply feature an AI agent?**
No. It matches a resume to real vacancies, ranks them with a score, and drafts a cover letter from a
template (or GPT-4o if a key is set). It does not decide or act on its own, and it never submits
applications: that would break the job sites' terms of service.

## Data

**4. Where does your data come from?**
Vacancies: live job boards (Remotive, RemoteOK, Arbeitnow; Adzuna if a key is set). Hiring trends:
the postings the app records in its `job_postings` table. Salary: official US data, a 2025 developer
survey for 17 countries, and labelled estimates for the rest. Risk model: a dataset of 110 jobs
that I labelled by judgement (`risk_data.py`).

**5. Is the hiring chart real?**
Yes. It counts real postings per week. It does not draw a chart until there are at least 4 full
weeks and 10 postings for the role, and it says so. Limits: the boards list only part of the market,
and expired postings are missing when recording starts.

**6. Why are some salaries "estimates"?**
Free, reliable salary data does not exist for every country. Those countries are marked low
confidence, and the range shown is an assumed band, not measured percentiles.

## Models and evaluation

**7. How accurate is the risk model?**
Leave-one-out on 110 jobs: 94.5% when a job's scores are known, 58.2% for an unseen job from its
title alone, 70.9% with a description. Always guessing the most common class gives 48.2%. See
section 2 of `EVALUATION.md`.

**8. Why not 90%+ on unseen jobs?**
Because a title alone says little about how routine a job is, and 110 labelled jobs is small. The
honest fix is more and better labelled data, and asking the user for a job description. The app also
reports a confidence level, and it is informative: close-match answers were right 68.8% of the time,
far-from-known ones 36.8%.

**9. Your labels are your own opinion. Doesn't that make the accuracy meaningless?**
It means the accuracy measures agreement with expert-judgement labels, not the real labour market.
I say this in the code, in `EVALUATION.md` and in the app's note. A stronger version would use
published occupation-level automation scores as labels. That is the main future work.

**10. What is leave-one-out validation and why use it?**
Train on all rows except one, predict that one, repeat for every row. With only 110 examples a single
train/test split would be too noisy and would waste data.

**11. Why RandomForest?**
It works well on small tables of numeric features, needs little tuning, and handles interactions
between the five scores. A simpler model would be a fair alternative; I did not claim it is the best.

**12. How do you handle a job the model has never seen?**
I compare its title (and description) with every known job using TF-IDF, estimate its five scores
from the 5 most similar jobs, and combine the forest's answer with a nearest-neighbour vote. The
answer says which jobs it leaned on and how far to trust it. If nothing matches, it shows only the
data's overall average and says so, rather than inventing a verdict.

**13. How good is skill extraction?**
On a held-out set of 30 hand-written cases (never used for tuning): precision 98.7%, recall 93.8%,
F1 96.2%. The original bare-name method scored F1 90.9%. The set is small and written by me, so it is
indicative. Known misses: word forms like "negotiated", and phrases like "project manager".

**14. How do you know the hiring forecast is any good?**
Right now I cannot say: it needs about two months of recorded postings. `evaluate_models.py` has a
rolling backtest that compares the straight line with two naive forecasts (same as last week,
average of the last four weeks). If the line does not beat them, it is not adding value.

## Engineering

**15. How is the app secured?**
Passwords are hashed with bcrypt; login uses JWT; the server refuses to start in production with the
default secret key; rate limiting protects login; resume uploads are limited to 5 MB and damaged
files return a clear error. Known gap: no automated frontend tests yet.

**16. What happens when an external service is down?**
Each feed fails independently and is cached. The app then shows what it has, or says plainly that
nothing was found and links to job boards. It never fills the gap with invented data (unless the
developer switches `DEMO_DATA_ENABLED` on for an offline demo).

**17. What would you improve with more time?**
A larger independently labelled dataset for the risk model; months of recorded postings to backtest
the forecast; frontend tests; and a better job-description-to-skills extractor that understands
word forms.

## If you are asked something you cannot answer

Say what you did measure, what you did not, and what you would do to find out. Examiners value that
more than a confident guess.
