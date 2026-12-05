"""Curated roadmaps: product, project, design, marketing, writing, finance and business roles."""
from __future__ import annotations

from app.services.roadmap_fields import field

FIELDS: list[dict] = [
    field(
        "product-management", "Product management", ["Product Manager"],
        ["project management", "agile", "stakeholder management", "data analysis", "communication", "user research"],
        found=[
            "Learn the product cycle: discovery, prioritisation, delivery and measurement (read Inspired by Marty Cagan or Cracking the PM Interview)",
            "Pick a product you use daily and write down its users, problem, business model and key metrics",
        ],
        c1=("Discovery & strategy", [
            "Run 5 user interviews about a real problem and summarise the insights",
            "Learn prioritisation frameworks (RICE, MoSCoW) and write a one-page product vision",
        ]),
        c2=("Execution & data", [
            "Write a PRD and 10 user stories with acceptance criteria for one feature",
            "Learn basic SQL and product analytics (funnels, retention, A/B tests)",
            "Learn working with engineers and designers in Agile sprints (Jira or Linear)",
        ]),
        project="Take a feature idea from problem to PRD, wireframe (Figma) and success metrics",
        capstone="Build a product case study: market, users, roadmap, trade-offs and a go-to-market plan",
        interview=[
            "Practise product sense ('improve X'), metrics ('why did engagement drop?') and execution questions out loud",
            "Prepare STAR stories about influencing without authority and making a hard prioritisation call",
        ],
        creds=["Product School or Reforge free resources", "Google Project Management Certificate (for delivery basics)", "Cracking the PM Interview (book)"],
    ),
    field(
        "project-program-management", "Project, program & agile delivery", ["Project Manager", "Program Manager", "Scrum Master"],
        ["project management", "agile", "scrum", "stakeholder management", "communication", "excel"],
        found=[
            "Learn the project lifecycle (initiate, plan, execute, monitor, close) and the difference between waterfall and Agile",
            "Learn the Scrum Guide and its roles, events and artifacts",
        ],
        c1=("Planning & control", [
            "Write a project charter, scope statement, work breakdown structure and schedule for a real project",
            "Learn risk registers, budgeting and tracking progress (earned-value basics)",
        ]),
        c2=("Tools & people", [
            "Learn Jira, Trello or MS Project and run a sprint board for a small team",
            "Practise facilitating stand-ups, planning, retrospectives and stakeholder updates",
            "Learn conflict resolution and how to escalate risks early",
        ]),
        project="Plan and run a real mini-project (a student event or app build) with a charter, schedule, risk log and retrospective",
        capstone="Write a lessons-learned report with metrics (on-time, scope, budget) and what you would change",
        interview=[
            "Prepare STAR stories on a project that slipped, a conflict with a stakeholder and a risk you prevented",
            "Be ready to explain how you would plan a project from a vague request",
        ],
        creds=["Google Project Management Certificate", "PMI CAPM (entry level; PMP needs experience)", "Professional Scrum Master I (PSM I) or CSM"],
    ),
    field(
        "ux-ui-design", "UX / UI & product design", ["UI/UX Designer", "Product Designer"],
        ["figma", "ui/ux design", "wireframing", "user research", "adobe xd", "communication"],
        found=[
            "Learn the UX process: research, define, ideate, prototype, test",
            "Learn Figma basics: frames, auto layout, components and prototyping",
        ],
        c1=("Research & structure", [
            "Interview 5 users, build personas/journey maps and define a clear problem statement",
            "Create user flows and low-fidelity wireframes for a mobile app",
        ]),
        c2=("Visual design & testing", [
            "Learn visual design basics: typography, colour, spacing, grids and accessibility (WCAG contrast)",
            "Build a small design system (colours, type, buttons, forms) in Figma",
            "Run a usability test with 5 people and fix the problems you find",
        ]),
        project="Design a complete app case study from research to a clickable prototype and usability test results",
        capstone="Publish a portfolio (Behance, Notion or your own site) with 2-3 case studies explaining your process and decisions",
        interview=[
            "Prepare to present a case study in 10 minutes: problem, your role, process, trade-offs and results",
            "Practise a whiteboard design challenge ('design an app for X') and talk through your thinking",
        ],
        creds=["Google UX Design Certificate", "Figma Learn (free)", "Nielsen Norman Group articles"],
    ),
    field(
        "graphic-design", "Graphic design", ["Graphic Designer"],
        ["adobe xd", "communication", "figma"],
        found=[
            "Learn design principles: layout, hierarchy, colour theory, typography and contrast",
            "Learn the tools: Adobe Photoshop, Illustrator and InDesign, or free alternatives (Figma, Canva, Affinity)",
        ],
        c1=("Core craft", [
            "Complete 30 small design exercises (logo, poster, social post, flyer) using the 30-day design challenge format",
            "Learn vector vs raster, print vs screen (CMYK vs RGB) and export settings",
        ]),
        c2=("Branding & real briefs", [
            "Design a complete brand identity: logo, palette, typography and usage rules",
            "Work from real briefs for a local business, club or non-profit and handle revisions",
            "Learn basic motion or UI mock-ups for social media",
        ]),
        project="Create a full brand-identity package for a real or imagined business",
        capstone="Publish a portfolio of 6-8 best pieces on Behance or Dribbble with a short note on the brief and result for each",
        interview=[
            "Prepare to explain the reasoning behind each portfolio piece and how you handled feedback",
            "Practise a timed design test (e.g. a poster in 2 hours)",
        ],
        creds=["Adobe tutorials and Adobe Certified Professional", "Skillshare or Domestika courses", "Canva Design School (free)"],
    ),
    field(
        "digital-marketing", "Digital marketing (SEO, social, campaigns)",
        ["Digital Marketing Specialist", "SEO Specialist", "Marketing Manager", "Social Media Manager"],
        ["seo", "content marketing", "google analytics", "communication", "data analysis"],
        found=[
            "Learn the marketing funnel (awareness, consideration, conversion, retention) and the 4 Ps",
            "Set up a small site or social account of your own to practise on",
        ],
        c1=("Search & content", [
            "Learn SEO: keyword research, on-page optimisation, technical basics and link building (Google Search Central, Ahrefs/Moz free guides)",
            "Publish 5 pieces of content and track which ones get traffic",
        ]),
        c2=("Paid, social & analytics", [
            "Learn Google Analytics 4 and Search Console: set up goals and read acquisition reports",
            "Run a small paid campaign on Google Ads or Meta Ads with a tiny budget, and compare results",
            "Learn email marketing basics and a content calendar for social media",
        ]),
        project="Grow a real or demo site/page: set goals, run content and one paid test, and report the results in numbers",
        capstone="Write a case study with before/after metrics (traffic, leads, cost per result) and what you would test next",
        interview=[
            "Prepare to talk metrics: CTR, CPC, conversion rate, CAC, ROAS and how you would improve each",
            "Be ready to build a basic marketing plan for a made-up product on the spot",
        ],
        creds=["Google Analytics certification (Skillshop, free)", "Google Ads certifications", "HubSpot Academy (free courses)", "Meta Blueprint"],
    ),
    field(
        "content-writing", "Content & technical writing", ["Content Writer", "Technical Writer"],
        ["communication", "seo", "content marketing"],
        found=[
            "Read a good style guide (Google developer documentation style guide or Microsoft Writing Style Guide) and learn plain-language writing",
            "Choose your niche (e.g. tech, health, finance, SaaS docs) and read 20 articles or docs in it",
        ],
        c1=("Craft", [
            "Write 5 articles or how-to guides (800-1500 words) and edit them hard for clarity and structure",
            "Learn headlines, structure, research and fact-checking",
        ]),
        c2=("Tools & specialisation", [
            "Learn Markdown, Git and docs-as-code basics (for technical writing) or SEO writing and keyword research (for content)",
            "Learn to document an API or product feature with examples (Swagger/OpenAPI, Postman docs) if you target technical writing",
            "Get feedback from an editor or peers and revise",
        ]),
        project="Write a complete user guide or API-docs set for a small open-source project, or a 5-article series in your niche",
        capstone="Publish a portfolio site with your best 5 samples; contribute one docs fix to an open-source project",
        interview=[
            "Prepare for a writing or editing test, and be ready to explain your process from brief to final draft",
            "Be ready to discuss how you work with experts and handle feedback and deadlines",
        ],
        creds=["Google Technical Writing courses (free)", "Write the Docs community", "HubSpot content marketing course (free)"],
    ),
    field(
        "financial-analysis", "Financial & investment analysis", ["Financial Analyst", "Investment Analyst"],
        ["excel", "financial modeling", "statistics", "data analysis", "communication"],
        found=[
            "Learn to read the three financial statements (income statement, balance sheet, cash flow) and how they link",
            "Master Excel for finance: formulas, lookups, pivot tables, scenario and sensitivity tables",
        ],
        c1=("Modelling", [
            "Build a three-statement model for a listed company from its annual report",
            "Learn valuation: DCF, comparable companies and key ratios",
        ]),
        c2=("Analysis & reporting", [
            "Learn budgeting, variance analysis and forecasting for corporate finance (FP&A)",
            "Learn basics of markets, risk and return and portfolio ideas if you target investment roles",
            "Practise writing a short investment memo or finance report with a clear recommendation",
        ]),
        project="Build a full valuation model of one public company and write a 2-page recommendation",
        capstone="Compare two companies with models and publish the analysis (e.g. on a blog or in a stock-pitch competition)",
        interview=[
            "Prepare technical questions: how the three statements link, DCF steps, WACC and working capital",
            "Practise a stock pitch and a case on why a company's margins changed",
        ],
        creds=["CFI FMVA (Financial Modeling & Valuation Analyst)", "CFA Level I (long-term investment path)", "Excel for finance courses (Coursera or Udemy)"],
    ),
    field(
        "accounting-audit", "Accounting & audit", ["Accountant", "Auditor"],
        ["excel", "accounting", "communication", "data analysis"],
        found=[
            "Learn double-entry bookkeeping, the accounting equation and the structure of financial statements",
            "Learn the accounting standards used in your country (IFRS or US GAAP) at an introductory level",
        ],
        c1=("Practical accounting", [
            "Learn accounting software (QuickBooks, Xero or Tally) and record a month of transactions for a sample business",
            "Learn bank reconciliation, payables/receivables, payroll basics and tax basics for your country",
        ]),
        c2=("Reporting, controls & audit", [
            "Prepare a trial balance and financial statements from raw transactions",
            "Learn internal controls, risk assessment and audit procedures (sampling, evidence, working papers)",
            "Strengthen Excel for accounting: lookups, pivot tables and reconciliations",
        ]),
        project="Keep full books for a sample business for 3 months and produce monthly statements",
        capstone="Write an audit-style review of a company's published accounts: key risks, tests you would run and findings",
        interview=[
            "Prepare technical questions on accruals, depreciation, reconciliations and revenue recognition",
            "Be ready to describe how you would test a control, and a time you found an error",
        ],
        creds=["ACCA, ICAP/ICMAP (Pakistan) or CPA / CMA depending on your country", "QuickBooks or Xero certification", "IFRS Foundation free resources"],
    ),
    field(
        "hr-recruiting", "HR & recruiting", ["HR Generalist", "Recruiter"],
        ["communication", "stakeholder management", "excel", "leadership", "negotiation"],
        found=[
            "Learn the HR functions: recruitment, onboarding, payroll, performance, employee relations and compliance",
            "Read your country's basic labour-law rules (contracts, leave, termination, minimum wage)",
        ],
        c1=("Talent acquisition", [
            "Learn to write a job description and a structured interview scorecard",
            "Learn sourcing: LinkedIn search, Boolean strings and an ATS (Applicant Tracking System) such as Greenhouse or Lever demo",
        ]),
        c2=("People operations", [
            "Learn onboarding, performance reviews and engagement surveys, and how to analyse HR metrics (time to hire, turnover) in Excel",
            "Practise handling a difficult conversation: complaint, warning or resignation",
            "Learn HRIS basics (BambooHR or similar) and data confidentiality rules",
        ]),
        project="Design a hiring process for one role: job post, sourcing plan, interview questions, scorecard and offer email",
        capstone="Build an onboarding plan and an HR metrics report for an imagined 50-person company",
        interview=[
            "Prepare STAR stories on mediating a conflict, handling confidential information and hiring under time pressure",
            "Be ready for scenario questions on discrimination complaints and performance problems",
        ],
        creds=["SHRM-CP or CIPD Level 3/5 (depending on your region)", "HR Certification Institute resources", "LinkedIn Learning recruiting courses"],
    ),
    field(
        "operations-supply-chain", "Operations & supply chain", ["Operations Manager", "Supply Chain Analyst"],
        ["excel", "supply chain management", "data analysis", "project management", "communication"],
        found=[
            "Learn the supply chain flow: plan, source, make, deliver, return, plus inventory and demand forecasting basics",
            "Master Excel for operations: pivot tables, lookups, forecasting and basic Solver",
        ],
        c1=("Process & inventory", [
            "Learn Lean basics (waste, 5S, value-stream mapping) and map one real process",
            "Learn inventory methods: EOQ, safety stock, ABC analysis and reorder points",
        ]),
        c2=("Analytics & systems", [
            "Learn SQL or Power BI for operational dashboards (on-time delivery, fill rate, cost per unit)",
            "Learn ERP concepts (SAP or Odoo demo) and procurement basics",
            "Learn quality tools: Six Sigma DMAIC and root-cause analysis",
        ]),
        project="Analyse a sample supply chain dataset: forecast demand, set reorder points and recommend cost savings",
        capstone="Write a process-improvement case: current state, data, proposed changes and expected savings",
        interview=[
            "Prepare case questions: 'deliveries are late, how do you find the cause?' and 'how would you cut inventory cost?'",
            "Be ready to describe a process you improved with numbers",
        ],
        creds=["Lean Six Sigma Yellow or Green Belt", "APICS CSCP (supply chain)", "Google Data Analytics Certificate"],
    ),
    field(
        "sales", "Sales & account management", ["Sales Executive", "Account Manager"],
        ["communication", "negotiation", "crm", "salesforce", "stakeholder management"],
        found=[
            "Learn the sales process: prospecting, qualification, discovery, demo, proposal, negotiation and close",
            "Pick a product or industry and learn its customers, pains and competitors deeply",
        ],
        c1=("Prospecting & discovery", [
            "Build a list of 50 target accounts and write 3 outreach messages (email, LinkedIn, phone script)",
            "Learn discovery questions and qualification frameworks (BANT or MEDDIC)",
        ]),
        c2=("Closing & CRM", [
            "Practise demos, objection handling and negotiation with a partner and record yourself",
            "Learn a CRM (HubSpot free CRM or Salesforce Trailhead) and track every lead and next step",
            "For account management: learn renewals, upsell and customer health tracking",
        ]),
        project="Run a real outreach experiment (50 contacts), track replies and meetings in a CRM and report the conversion rates",
        capstone="Create a sales playbook for one product: ideal customer, pitch, objections and pricing responses",
        interview=[
            "Prepare to sell a pen or your own product live, and give numbers from your outreach experiment",
            "Be ready for questions on quota, a lost deal and a hard negotiation",
        ],
        creds=["HubSpot Sales Software and Inbound Sales certifications (free)", "Salesforce Trailhead (free)", "The Challenger Sale / SPIN Selling (books)"],
    ),
    field(
        "customer-support-success", "Customer support & success", ["Customer Support Specialist", "Customer Success Manager"],
        ["communication", "problem solving", "crm", "stakeholder management", "excel"],
        found=[
            "Learn the support basics: tone, empathy, active listening, writing clear replies and de-escalation",
            "Learn a help-desk tool (Zendesk, Freshdesk or HubSpot Service Hub free tier)",
        ],
        c1=("Service excellence", [
            "Write 20 sample replies for common complaints (refund, delay, bug) and review them for clarity and tone",
            "Learn support metrics: first response time, resolution time, CSAT and NPS",
        ]),
        c2=("Customer success", [
            "Learn onboarding, product adoption, health scores and churn signals for subscription products",
            "Learn to run a customer check-in or quarterly business review with clear goals",
            "Learn basic product knowledge for one software tool deeply and build a help-centre article set",
        ]),
        project="Build a mini help centre (10 articles + reply templates) for a product you know well",
        capstone="Create a customer-success plan for one account: goals, onboarding steps, health metrics and a renewal strategy",
        interview=[
            "Prepare STAR stories on calming an angry customer and on helping a customer reach a goal",
            "Be ready for role-plays: a refund request, a bug report and a customer thinking about leaving",
        ],
        creds=["HubSpot Academy Customer Service (free)", "Zendesk training (free)", "Gainsight Pulse resources on customer success"],
    ),
    field(
        "management-consulting", "Management consulting", ["Management Consultant"],
        ["communication", "problem solving", "excel", "data analysis", "critical thinking", "stakeholder management"],
        found=[
            "Learn structured problem solving: issue trees, MECE, hypothesis-driven work (read Case in Point or the Bain/McKinsey guides)",
            "Master Excel and PowerPoint basics: clean charts, one message per slide",
        ],
        c1=("Case-solving craft", [
            "Practise 15 case interviews with a partner (profitability, market entry, pricing, operations)",
            "Learn quick maths (percentages, break-even, growth rates) and practise daily",
        ]),
        c2=("Analysis & communication", [
            "Learn to size a market top-down and bottom-up, and read a company's financials",
            "Learn to write a one-page executive summary that leads with the answer",
            "Do a real mini-engagement: analyse a local business and present recommendations",
        ]),
        project="Do a mini-consulting project for a small business or club: diagnose a problem, analyse data and present a deck",
        capstone="Join a case competition or a consulting club, and record a full 30-minute case you solved",
        interview=[
            "Prepare structured answers and quick-maths drills, and practise 'tell me about a time you led' stories",
            "Practise live cases aloud with a timer and get feedback on structure and clarity",
        ],
        creds=["Case in Point (book)", "Bain, McKinsey and BCG free case-interview guides", "University consulting clubs and case competitions"],
    ),
]
