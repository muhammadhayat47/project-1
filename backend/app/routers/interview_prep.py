"""Interview Prep Module - preparation resources and tracking."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import db_models, schemas
from app.security import get_current_user

router = APIRouter(prefix="/api/interview-prep", tags=["interview-prep"])


# Interview Prep Tracking
@router.post("/create", response_model=schemas.InterviewPrepOut)
def create_interview_prep(
    payload: schemas.InterviewPrepRequest,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prep = db_models.InterviewPrep(
        owner_id=current_user.id,
        job_title=payload.job_title,
        company=payload.company,
        interview_date=payload.interview_date,
        interview_type=payload.interview_type,
        notes=payload.notes,
    )
    db.add(prep)
    db.commit()
    db.refresh(prep)
    return prep


@router.get("/", response_model=list[schemas.InterviewPrepOut])
def get_interview_preps(
    status: str | None = None,
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(db_models.InterviewPrep).filter(
        db_models.InterviewPrep.owner_id == current_user.id
    )

    if status:
        query = query.filter(db_models.InterviewPrep.prep_status == status)

    return query.order_by(db_models.InterviewPrep.interview_date.asc()).all()


@router.put("/{prep_id}/status", response_model=schemas.InterviewPrepOut)
def update_prep_status(
    prep_id: int,
    new_status: str,  # not_started | in_progress | completed
    current_user: db_models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prep = db.query(db_models.InterviewPrep).filter(
        db_models.InterviewPrep.id == prep_id,
        db_models.InterviewPrep.owner_id == current_user.id,
    ).first()

    if not prep:
        raise HTTPException(status_code=404, detail="Interview prep not found")

    prep.prep_status = new_status
    db.commit()
    db.refresh(prep)
    return prep


# Interview Questions & Tips
INTERVIEW_QUESTIONS = {
    "behavioral": [
        {
            "question": "Tell me about a time you had to work with a difficult team member.",
            "tips": [
                "Use the STAR method (Situation, Task, Action, Result)",
                "Focus on what you learned",
                "Show empathy and communication skills",
                "Avoid blaming others"
            ],
            "sample_answer": "In my previous role, I worked with a developer who was resistant to code reviews. I scheduled a one-on-one to understand their concerns, explained the benefits of reviews for code quality, and offered to review their code first to lead by example. Eventually, they became one of our most diligent reviewers.",
            "common_mistakes": [
                "Speaking negatively about colleagues",
                "Not taking responsibility",
                "Overly long or vague answers",
                "Focusing on the problem rather than the solution"
            ]
        },
        {
            "question": "Describe a situation where you failed. What did you learn?",
            "tips": [
                "Pick a real failure, not a minor mistake",
                "Focus on learning and growth",
                "Show what you did to improve",
                "Be honest and humble"
            ],
            "sample_answer": "I once missed a critical project deadline because I underestimated the complexity. I learned to break tasks into smaller chunks and communicate risks early. Now I use buffer time in my estimates and have improved my delivery rate.",
            "common_mistakes": [
                "Choosing an example that reflects badly on character",
                "Not showing what you learned",
                "Making excuses",
                "Claiming you've never failed"
            ]
        },
    ],
    "technical": [
        {
            "question": "Explain [technology/concept] and its use cases.",
            "tips": [
                "Start with basics, go deeper based on interviewer's cues",
                "Use real-world examples",
                "Explain why it matters",
                "Be honest if you don't know something"
            ],
            "sample_answer": "Microservices is an architecture where an application is broken into small, independent services. Each service handles a specific business capability and communicates via APIs. It's useful for scaling specific features without scaling the entire app.",
            "common_mistakes": [
                "Being too technical for the audience",
                "Making up information",
                "Not relating it to business value",
                "Going too deep into implementation details"
            ]
        },
    ],
    "situational": [
        {
            "question": "How would you handle a situation where you disagree with your manager?",
            "tips": [
                "Show respect for authority while advocating for your perspective",
                "Focus on data and reasoning",
                "Be willing to be convinced",
                "Suggest discussing in private"
            ],
            "sample_answer": "I would request a private meeting to discuss my concerns respectfully. I'd prepare data and reasoning to support my view, listen to their perspective, and focus on finding the best solution for the team.",
            "common_mistakes": [
                "Being defensive or dismissive",
                "Publicly disagreeing",
                "Not respecting hierarchy",
                "Making it personal"
            ]
        },
    ],
    "role-specific": [
        {
            "question": "What interests you about this role?",
            "tips": [
                "Show genuine enthusiasm",
                "Connect it to your skills and goals",
                "Mention specific projects or technologies",
                "Show you've researched the company"
            ],
            "sample_answer": "I'm excited about this role because it combines backend development with machine learning, two areas I'm passionate about. Your company's work on real-time recommendations aligns with my career goals.",
            "common_mistakes": [
                "Generic answers that apply to any job",
                "Focusing only on salary/benefits",
                "Not showing research",
                "Sounding desperate"
            ]
        },
    ]
}


@router.get("/questions", response_model=list[schemas.InterviewQuestionOut])
def get_interview_questions(
    category: str | None = None,
    role: str | None = None,
):
    """Get interview questions filtered by category or role."""
    questions = []

    cats = [category] if category else list(INTERVIEW_QUESTIONS.keys())

    for cat in cats:
        if cat in INTERVIEW_QUESTIONS:
            for q in INTERVIEW_QUESTIONS[cat]:
                questions.append(schemas.InterviewQuestionOut(
                    id=len(questions) + 1,
                    category=cat,
                    question=q["question"],
                    role=role,
                    company=None,
                    tips=q["tips"],
                ))

    return questions


@router.get("/mock-interview", response_model=schemas.MockInterviewOut)
def get_mock_interview_question(
    category: str | None = None,
):
    """Get a random mock interview question with sample answer."""
    import random

    cats = [category] if category else list(INTERVIEW_QUESTIONS.keys())
    cat = random.choice(cats)
    question_data = random.choice(INTERVIEW_QUESTIONS[cat])

    return schemas.MockInterviewOut(
        question=question_data["question"],
        category=cat,
        tips=question_data["tips"],
        sample_answer=question_data["sample_answer"],
        common_mistakes=question_data["common_mistakes"],
    )


@router.get("/tips-by-role/{role}")
def get_interview_tips_by_role(role: str):
    """Get curated tips for specific roles."""
    role_tips = {
        "Software Engineer": [
            "Practice coding problems (LeetCode, HackerRank)",
            "Be ready to explain your approach before coding",
            "Test your code with edge cases",
            "Think out loud during problem-solving",
            "Ask clarifying questions",
        ],
        "Product Manager": [
            "Prepare a case study of a product you know",
            "Be ready to prioritize features",
            "Focus on user empathy and data",
            "Practice thinking frameworks (RICE, MoSCoW)",
            "Have examples of stakeholder management",
        ],
        "Data Scientist": [
            "Prepare to explain your data projects",
            "Know your ML algorithms and when to use them",
            "Be ready to discuss trade-offs",
            "Practice SQL and Python coding",
            "Have a statistics foundation",
        ],
        "Designer": [
            "Prepare your portfolio with case studies",
            "Practice explaining your design decisions",
            "Be ready to do a design challenge",
            "Know design tools well",
            "Discuss user research and validation",
        ],
    }

    return {
        "role": role,
        "tips": role_tips.get(role, [
            "Research the company thoroughly",
            "Prepare examples of your work",
            "Practice your elevator pitch",
            "Prepare thoughtful questions for the interviewer",
            "Arrive/log in 5-10 minutes early",
        ])
    }
