"""
Skill Gap Analyzer module.

Two techniques, both running locally with no external calls:
  1. Taxonomy-based skill extraction: word-boundary regex matching against a curated skills list,
     with aliases ("JS", "K8s", "Postgres", "Power-BI"), plurals ("APIs") and guards for skills
     whose names are ordinary words or letters ("Go", "R"). A lightweight stand-in for NER.
  2. TF-IDF + cosine similarity between the full resume and job description text, for an overall
     CV-to-job match percentage.

Measured quality of the extraction (precision / recall on a hand-written test set) is reported by
backend/evaluate_models.py and EVALUATION.md.
"""
from __future__ import annotations

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.utils.taxonomy import COURSE_CATALOG, DEFAULT_COURSE, SKILLS_TAXONOMY

# Other ways people write a skill, as regex fragments matched on lower-case text. A skill name
# that is also an ordinary word or a single letter ("go", "r") is NOT matched by its bare name: see
# _CASE_SENSITIVE below.
_ALIASES: dict[str, list[str]] = {
    "javascript": [r"(?<!\.)js", r"ecmascript", r"es6"],  # "JS" counts, but not the ".js" in Next.js / Vue.js
    "typescript": [],
    "c#": [r"c sharp", r"csharp"],
    "go": [r"golang", r"go (?:programming|language|lang|developer)"],
    "r": [r"r (?:programming|language|studio)", r"rstudio"],
    "sql": [r"mysql", r"mariadb", r"sqlite", r"t-sql", r"pl/sql", r"plsql", r"postgres(?:ql)?", r"mssql"],
    "react": [r"reactjs", r"react\.js"],
    "next.js": [r"nextjs"],
    "node.js": [r"nodejs", r"node js"],
    "vue": [r"vuejs", r"vue\.js"],
    "angular": [r"angularjs"],
    "html": [r"html5"],
    "css": [r"css3"],
    "tailwind css": [r"tailwind", r"tailwindcss"],
    "rest api": [r"restful(?: apis?)?", r"rest apis?"],
    "spring boot": [r"springboot", r"spring framework"],
    "docker": [r"dockerfile", r"containeri[sz]ation"],
    "kubernetes": [r"k8s", r"kubectl", r"helm"],
    "aws": [r"amazon web services", r"ec2"],
    "azure": [r"microsoft azure"],
    "gcp": [r"google cloud(?: platform)?"],
    "ci/cd": [r"ci cd", r"cicd", r"continuous integration", r"continuous delivery", r"github actions", r"gitlab ci", r"jenkins", r"circleci", r"azure devops", r"devops pipelines?", r"build pipelines?", r"deployment pipelines?"],
    "git": [r"github", r"gitlab", r"bitbucket"],
    "postgresql": [r"postgres", r"psql"],
    "mongodb": [r"mongo"],
    "spark": [r"pyspark", r"apache spark"],
    "machine learning": [r"machine-learning", r"ml engineer"],
    "deep learning": [r"neural networks?", r"deep-learning"],
    "nlp": [r"natural language processing"],
    "computer vision": [r"computer-vision", r"opencv"],
    "scikit-learn": [r"scikit learn", r"sklearn"],
    "pytorch": [r"torch"],
    "data analysis": [r"data analytics", r"analy[sz]ing data"],
    "data visualization": [r"data visuali[sz]ation", r"dashboards?"],
    "statistics": [r"statistical (?:analysis|modell?ing|methods)"],
    "a/b testing": [r"a/b tests?", r"ab testing", r"split testing"],
    "llm": [r"large language models?", r"gpt", r"langchain", r"openai"],
    "power bi": [r"powerbi", r"power-bi"],
    "sql server": [r"mssql", r"ms sql", r"microsoft sql server"],
    "figma": [],
    "ui/ux design": [r"ui/ux", r"ux", r"ui design", r"user experience", r"user interface design"],
    "user research": [r"ux research", r"usability testing", r"user interviews"],
    "project management": [r"pmp", r"project planning"],
    "agile": [r"kanban"],
    "stakeholder management": [r"stakeholder engagement"],
    "seo": [r"search engine optimi[sz]ation"],
    "crm": [r"customer relationship management", r"hubspot"],
    "financial modeling": [r"financial modell?ing"],
    "accounting": [r"bookkeeping", r"accounts payable", r"accounts receivable"],
    "supply chain management": [r"supply chain", r"logistics"],
}

# Skills that are also ordinary words or letters. They count only in an unmistakable form: a
# capitalised "Go" / "R" / "Node" / "ML" sitting in a list ("Python, Go, Rust", "Used Go, Python",
# "Go/Rust", "(R)") or ending a sentence. This is why "R&D", "ready to go" and "go to market" do
# not create false skills. Matched on the original, case-preserved text.
def _in_list(word: str) -> re.Pattern:
    return re.compile(
        r"(?<![A-Za-z0-9.])" + word + r"(?=\s*[,/;|)])"              # Go, ...   Go/...   (Go)
        r"|(?:(?<=[,/;|(] )|(?<=[,/;|(]))" + word + r"\b(?=\s*(?:[,/;|).]|$))",  # ..., Go   (Go
        re.M,
    )


_CASE_SENSITIVE: dict[str, list[re.Pattern]] = {
    "go": [_in_list("Go")],
    "r": [_in_list("R")],
    "node.js": [re.compile(r"(?<![A-Za-z0-9])Node(?=\s*[,/;|)]|\s+and\b)")],
    "machine learning": [re.compile(r"(?<![A-Za-z0-9])ML(?![A-Za-z0-9])")],
}
# These are matched ONLY through their aliases / case-sensitive forms, never by the bare word.
_NO_BARE_NAME = {"go", "r"}


def _compile(skill: str) -> re.Pattern:
    alternatives = [] if skill in _NO_BARE_NAME else [re.escape(skill.lower())]
    alternatives += _ALIASES.get(skill, [])
    # a space in a name also matches a line break or double space in a pasted resume
    body = "|".join(a.replace(r"\ ", r"\s+").replace(" ", r"\s+") for a in alternatives)
    # optional plural ("APIs", "dashboards") and a clean word edge on both sides
    return re.compile(r"(?<![a-z0-9])(?:" + body + r")(?:s|es)?(?![a-z0-9])")


_PATTERNS = {skill: _compile(skill) for skill in SKILLS_TAXONOMY}


def extract_skills(text: str) -> set[str]:
    text_l = text.lower()
    found = {skill for skill, pattern in _PATTERNS.items() if pattern.search(text_l)}
    for skill, patterns in _CASE_SENSITIVE.items():
        if skill in SKILLS_TAXONOMY and any(p.search(text) for p in patterns):
            found.add(skill)
    return found


def analyze_gap(resume_text: str, job_description: str) -> dict:
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_description)

    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)

    # Text similarity between the whole resume and the whole job description. Plain term
    # frequency with NO idf weighting: with only two documents, idf would give words that appear
    # in BOTH texts a lower weight than words in just one, which is the opposite of what a
    # similarity score should do.
    try:
        vec = TfidfVectorizer(stop_words="english", sublinear_tf=True, use_idf=False, max_features=5000)
        tfidf = vec.fit_transform([resume_text, job_description])
        semantic_sim = float(cosine_similarity(tfidf[0], tfidf[1])[0][0])
    except ValueError:
        semantic_sim = 0.0

    note = None
    if jd_skills:
        # skill coverage is the main signal; text similarity lets a strong topical match with
        # different wording still count for something
        coverage = len(matched) / len(jd_skills)
        match_score = round((0.65 * coverage + 0.35 * semantic_sim) * 100, 1)
    else:
        # nothing from our skills list in the job text: coverage would be 0 and would wrongly
        # drag the score to the floor, so use text similarity alone and say so
        match_score = round(semantic_sim * 100, 1)
        note = ("No skills from our skills list were found in this job description, "
                "so the score uses text similarity only.")

    recommended_courses = []
    for skill in missing[:6]:
        courses = COURSE_CATALOG.get(skill, [DEFAULT_COURSE])
        recommended_courses.append({"skill": skill, "courses": courses})

    return {
        "match_score_pct": match_score,
        "matched_skills": matched,
        "missing_skills": missing,
        "resume_skill_count": len(resume_skills),
        "jd_skill_count": len(jd_skills),
        "recommended_courses": recommended_courses,
        "note": note,
    }
