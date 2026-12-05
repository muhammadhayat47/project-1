"""Training data for the AI Job Risk model: how exposed a job is to automation.

HONEST NOTE ON THE LABELS. Every row below (the five 0-1 scores and the High / Medium /
Low label) is an expert-judgement estimate written by the project author, consistent in
direction with published automation-risk research (for example Frey & Osborne 2017, OECD
2019) but NOT copied from any dataset. They are therefore opinions, not measurements. The
model's measured accuracy (see backend/evaluate_models.py and EVALUATION.md) tells you how
well it reproduces and generalises THESE labels, not how well it predicts the real labour
market.

The five scores (0 = none, 1 = all of the job):
  routineness  - share of the work that is repetitive, rule-based tasks
  creativity   - original judgement, design, strategy, problem framing
  social       - persuasion, care, negotiation, face-to-face relationships
  physical     - hands-on work in unpredictable physical settings
  data_driven  - work done on structured data / documents

Label meaning: High = most core tasks are routine and could be automated within roughly
10-15 years; Medium = a real mix; Low = mostly judgement, creativity, relationships or skilled
physical work.

Each row also has a one-sentence task description. The model uses these sentences to
estimate scores for a job title it has never seen (by finding the most similar known jobs).
"""
from __future__ import annotations

# (title, routineness, creativity, social, physical, data_driven, label, task description)
_ROWS: list[tuple] = [
    # --- the original 30 rows (scores and labels unchanged) ---
    ("Data Entry Clerk", 0.95, 0.05, 0.10, 0.05, 0.90, "High", "type information from documents into databases and spreadsheets, check records for errors, repetitive keying"),
    ("Cashier", 0.85, 0.05, 0.30, 0.20, 0.60, "High", "scan items, process payments and give change at a till, bag goods, repetitive checkout"),
    ("Telemarketer", 0.80, 0.10, 0.40, 0.05, 0.50, "High", "make scripted outbound phone calls to sell products, follow a call script, log results"),
    ("Bookkeeper", 0.80, 0.10, 0.20, 0.02, 0.85, "High", "record daily financial transactions, reconcile bank statements, process invoices and payroll entries"),
    ("Assembly Line Worker", 0.90, 0.05, 0.10, 0.90, 0.30, "High", "repeat the same assembly steps on a production line, fit parts, operate simple machines"),
    ("Proofreader", 0.75, 0.15, 0.10, 0.02, 0.55, "High", "read text to find spelling and grammar mistakes, check formatting against a style guide"),
    ("Toll Booth Operator", 0.92, 0.02, 0.15, 0.30, 0.20, "High", "collect road tolls, give change, direct drivers, repetitive transactions in a booth"),
    ("Paralegal", 0.60, 0.25, 0.30, 0.02, 0.70, "Medium", "research case law, draft legal documents, organise case files, review contracts for a lawyer"),
    ("Financial Analyst", 0.55, 0.30, 0.40, 0.02, 0.85, "Medium", "build financial models, analyse company accounts, prepare forecasts and reports for managers"),
    ("Customer Support Specialist", 0.60, 0.20, 0.70, 0.05, 0.40, "Medium", "answer customer questions by chat, email and phone, solve account problems, follow support scripts"),
    ("Marketing Coordinator", 0.45, 0.55, 0.55, 0.05, 0.50, "Medium", "schedule campaigns, write social posts, coordinate events, report on campaign results"),
    ("QA Engineer", 0.55, 0.35, 0.30, 0.02, 0.60, "Medium", "write and run test cases, find software bugs, automate regression tests, report defects"),
    ("Electrician", 0.35, 0.40, 0.50, 0.85, 0.15, "Medium", "install and repair electrical wiring and equipment in buildings, read blueprints, work on site"),
    ("Truck Driver", 0.70, 0.10, 0.20, 0.80, 0.25, "Medium", "drive freight over long distances, load and check cargo, follow routes and delivery schedules"),
    ("HR Generalist", 0.50, 0.35, 0.75, 0.02, 0.45, "Medium", "handle employee questions, onboarding, payroll and leave records, advise managers on people issues"),
    ("Recruiter", 0.50, 0.30, 0.80, 0.02, 0.45, "Medium", "source candidates, screen CVs, schedule interviews, negotiate offers with applicants"),
    ("Business Analyst", 0.45, 0.45, 0.55, 0.02, 0.75, "Medium", "gather requirements from stakeholders, document business processes, analyse data to improve operations"),
    ("Graphic Designer", 0.30, 0.85, 0.30, 0.05, 0.30, "Low", "create logos, layouts and visuals for brands, choose colours and typography, work to a creative brief"),
    ("Registered Nurse", 0.25, 0.40, 0.90, 0.60, 0.35, "Low", "assess and care for patients, give medication, monitor their condition, support families, work with doctors"),
    ("Software Engineer", 0.35, 0.75, 0.40, 0.02, 0.55, "Low", "design, write, test and maintain software, solve technical problems, work in a team"),
    ("Product Manager", 0.25, 0.65, 0.85, 0.02, 0.45, "Low", "decide what product to build, talk to users and engineers, set priorities and product strategy"),
    ("Psychologist", 0.15, 0.55, 0.95, 0.05, 0.25, "Low", "counsel patients, assess mental health, plan therapy, build trust in one-to-one sessions"),
    ("Data Scientist", 0.35, 0.70, 0.40, 0.02, 0.90, "Low", "frame business problems, build statistical and machine learning models, explain results to decision makers"),
    ("Teacher", 0.25, 0.60, 0.90, 0.10, 0.30, "Low", "plan lessons, teach students, manage a classroom, give feedback and support individual learners"),
    ("UI/UX Designer", 0.25, 0.85, 0.55, 0.02, 0.35, "Low", "research users, design app screens and flows, prototype interfaces, test usability with people"),
    ("ML Engineer", 0.30, 0.65, 0.35, 0.02, 0.92, "Low", "train, evaluate and deploy machine learning models, build data pipelines for models"),
    ("Physician", 0.15, 0.45, 0.90, 0.40, 0.40, "Low", "diagnose illness, decide treatment, examine patients, communicate with patients and families"),
    ("Skilled Tradesperson (Plumber)", 0.30, 0.35, 0.55, 0.90, 0.10, "Low", "install and repair pipes and fixtures in homes, diagnose leaks on site, work with tools in tight spaces"),
    ("Event Planner", 0.30, 0.65, 0.85, 0.20, 0.30, "Low", "plan weddings and conferences, negotiate with venues and suppliers, solve problems on the day"),
    ("Management Consultant", 0.20, 0.60, 0.85, 0.02, 0.65, "Low", "diagnose business problems, present recommendations to executives, structure analysis and persuade clients"),
    # --- software, data and AI ---
    ("Frontend Developer", 0.35, 0.70, 0.35, 0.02, 0.45, "Low", "build web user interfaces with HTML, CSS and JavaScript, make pages responsive and accessible"),
    ("Backend Developer", 0.35, 0.65, 0.30, 0.02, 0.55, "Low", "build server-side APIs and databases, design data models, handle authentication and performance"),
    ("Full Stack Developer", 0.35, 0.70, 0.35, 0.02, 0.50, "Low", "build both the web interface and the server and database of an application end to end"),
    ("Mobile App Developer", 0.35, 0.70, 0.35, 0.02, 0.45, "Low", "build iOS and Android apps, design screens, connect apps to servers, publish to app stores"),
    ("Game Developer", 0.30, 0.85, 0.40, 0.02, 0.45, "Low", "program gameplay, physics and game systems, work with artists and designers on creative game ideas"),
    ("Embedded Systems Engineer", 0.35, 0.65, 0.30, 0.35, 0.50, "Low", "program microcontrollers and devices, work with hardware, sensors and real-time constraints"),
    ("Blockchain Developer", 0.35, 0.65, 0.30, 0.02, 0.55, "Low", "write and audit smart contracts, design decentralised applications, reason about security"),
    ("Data Analyst", 0.55, 0.35, 0.40, 0.02, 0.90, "Medium", "clean data, write SQL queries, build dashboards and reports, answer business questions with numbers"),
    ("Data Engineer", 0.50, 0.45, 0.30, 0.02, 0.90, "Medium", "build and maintain data pipelines, move data into warehouses, schedule jobs, monitor data quality"),
    ("Machine Learning Engineer", 0.30, 0.70, 0.35, 0.02, 0.92, "Low", "build, train and deploy machine learning systems, tune models, monitor them in production"),
    ("AI Engineer", 0.30, 0.75, 0.40, 0.02, 0.88, "Low", "design applications on top of language models, retrieval and agents, evaluate and improve their answers"),
    ("Business Intelligence Analyst", 0.55, 0.35, 0.45, 0.02, 0.90, "Medium", "build recurring dashboards and reports from company data, define metrics, explain trends to managers"),
    ("Statistician", 0.50, 0.45, 0.30, 0.02, 0.95, "Medium", "design experiments and surveys, apply statistical tests, model uncertainty, report findings"),
    ("Research Scientist", 0.20, 0.90, 0.40, 0.15, 0.80, "Low", "invent new methods, design experiments, write papers, pursue open-ended scientific questions"),
    ("Systems Analyst", 0.45, 0.45, 0.55, 0.02, 0.70, "Medium", "study how an organisation uses information systems, specify requirements and improvements for them"),
    # --- security and IT operations ---
    ("Cybersecurity Analyst", 0.45, 0.50, 0.40, 0.02, 0.75, "Medium", "monitor security alerts, investigate incidents, review logs, apply security policies"),
    ("Penetration Tester", 0.30, 0.75, 0.30, 0.02, 0.60, "Low", "ethically attack systems to find vulnerabilities, think like an adversary, write findings reports"),
    ("Security Engineer", 0.35, 0.65, 0.35, 0.02, 0.65, "Low", "design and build security controls, harden systems, respond to complex threats"),
    ("Information Security Manager", 0.25, 0.55, 0.80, 0.02, 0.55, "Low", "set security strategy, manage a security team, advise executives on risk, handle major incidents"),
    ("IT Support Specialist", 0.65, 0.25, 0.65, 0.20, 0.40, "High", "reset passwords, fix common computer problems by following checklists, answer help desk tickets"),
    ("IT Manager", 0.20, 0.55, 0.85, 0.02, 0.50, "Low", "manage IT staff and budgets, choose vendors, align technology with business goals"),
    ("Systems Administrator", 0.55, 0.40, 0.35, 0.25, 0.60, "Medium", "maintain servers and networks, apply updates, manage user accounts, monitor system health"),
    ("Network Engineer", 0.45, 0.50, 0.35, 0.30, 0.60, "Medium", "design and maintain computer networks, configure routers and switches, troubleshoot outages"),
    ("Cloud Engineer", 0.40, 0.60, 0.30, 0.02, 0.60, "Low", "build and operate cloud infrastructure, automate deployments, balance cost, reliability and security"),
    ("Cloud Architect", 0.20, 0.75, 0.55, 0.02, 0.60, "Low", "design large cloud systems, make trade-offs between cost, risk and performance, guide teams"),
    ("DevOps Engineer", 0.40, 0.60, 0.30, 0.02, 0.60, "Low", "automate build and release pipelines, manage infrastructure as code, improve developer workflows"),
    ("Site Reliability Engineer", 0.35, 0.65, 0.35, 0.02, 0.65, "Low", "keep large services reliable, respond to incidents, design monitoring and capacity plans"),
    ("Database Administrator", 0.55, 0.40, 0.30, 0.02, 0.80, "Medium", "tune and back up databases, manage access, plan recovery, keep data available and fast"),
    ("Solutions Architect", 0.20, 0.70, 0.80, 0.02, 0.55, "Low", "design technical solutions for customer needs, explain trade-offs, work with sales and engineers"),
    ("Technical Support Engineer", 0.60, 0.35, 0.65, 0.10, 0.50, "Medium", "diagnose customer software problems, reproduce bugs, guide customers through fixes, escalate to engineers"),
    # --- product, project, design ---
    ("Project Manager", 0.35, 0.45, 0.85, 0.02, 0.50, "Low", "plan schedules and budgets, coordinate people, manage risks and stakeholders, keep projects on track"),
    ("Scrum Master", 0.35, 0.40, 0.90, 0.02, 0.40, "Low", "facilitate agile team meetings, remove blockers, coach the team on its process"),
    ("Program Manager", 0.25, 0.55, 0.85, 0.02, 0.55, "Low", "coordinate several related projects, align teams and executives, manage dependencies and strategy"),
    ("Product Designer", 0.25, 0.85, 0.60, 0.02, 0.40, "Low", "design whole product experiences, research users, craft interfaces and iterate with engineers"),
    # --- marketing and writing ---
    ("Digital Marketing Specialist", 0.50, 0.55, 0.50, 0.02, 0.65, "Medium", "run online ad campaigns, optimise email and social channels, analyse marketing metrics"),
    ("SEO Specialist", 0.60, 0.45, 0.30, 0.02, 0.75, "Medium", "research keywords, optimise web pages for search engines, track rankings and traffic"),
    ("Content Writer", 0.55, 0.65, 0.30, 0.02, 0.45, "Medium", "write blog posts, articles and web copy to a brief, research topics, edit for clarity"),
    ("Social Media Manager", 0.45, 0.65, 0.65, 0.02, 0.50, "Medium", "plan and post social content, reply to followers, handle brand reputation, report engagement"),
    ("Marketing Manager", 0.25, 0.70, 0.80, 0.02, 0.55, "Low", "set marketing strategy, lead the team, manage budgets, position the brand in the market"),
    ("Technical Writer", 0.60, 0.45, 0.35, 0.02, 0.50, "High", "write user guides and product documentation from specifications, follow style guides, update manuals"),
    # --- finance and business ---
    ("Accountant", 0.80, 0.15, 0.30, 0.02, 0.92, "High", "prepare ledgers, tax returns and financial statements, reconcile accounts, follow accounting rules"),
    ("Investment Analyst", 0.45, 0.45, 0.45, 0.02, 0.90, "Medium", "research companies and markets, value investments, write recommendations for portfolio managers"),
    ("Auditor", 0.70, 0.25, 0.40, 0.02, 0.88, "High", "check financial records against rules, sample transactions, test controls, write audit reports"),
    ("Operations Manager", 0.30, 0.50, 0.80, 0.15, 0.55, "Low", "run daily operations, manage staff, improve processes, solve problems across departments"),
    ("Supply Chain Analyst", 0.60, 0.35, 0.45, 0.05, 0.85, "Medium", "track inventory and shipments, forecast demand, analyse logistics costs, report on suppliers"),
    ("Sales Executive", 0.40, 0.40, 0.90, 0.05, 0.40, "Low", "find and meet prospective customers, understand their needs, negotiate and close deals"),
    ("Account Manager", 0.30, 0.40, 0.90, 0.02, 0.40, "Low", "manage relationships with key clients, handle renewals and upsells, solve client problems"),
    ("Customer Success Manager", 0.30, 0.45, 0.90, 0.02, 0.50, "Low", "help customers get value from a product, run onboarding and reviews, prevent churn through relationships"),
    # --- engineering and public service ---
    ("Civil Engineer", 0.30, 0.60, 0.55, 0.45, 0.55, "Low", "design and supervise roads, bridges and buildings, inspect sites, solve structural problems"),
    ("Mechanical Engineer", 0.30, 0.65, 0.45, 0.35, 0.55, "Low", "design machines and mechanical parts, test prototypes, solve manufacturing problems"),
    ("Electrical Engineer", 0.30, 0.65, 0.40, 0.30, 0.60, "Low", "design circuits and power systems, test equipment, solve electrical faults, ensure safety"),
    # --- extra occupations outside the app's list, to teach the model more routine-work patterns ---
    ("Payroll Clerk", 0.90, 0.05, 0.15, 0.02, 0.90, "High", "calculate wages and deductions, enter timesheets, issue payslips following fixed rules"),
    ("Bank Teller", 0.80, 0.05, 0.55, 0.02, 0.70, "High", "process deposits and withdrawals, verify identity, handle cash, follow set banking procedures"),
    ("Receptionist", 0.75, 0.10, 0.60, 0.05, 0.35, "High", "answer phones, greet visitors, book appointments, route messages and mail"),
    ("Travel Agent", 0.70, 0.20, 0.55, 0.02, 0.55, "High", "search and book flights and hotels, apply fares and rules, produce itineraries for customers"),
    ("Tax Preparer", 0.85, 0.10, 0.35, 0.02, 0.88, "High", "collect income documents, fill in tax forms following rules, calculate tax owed or refunded"),
    ("Warehouse Picker", 0.85, 0.05, 0.10, 0.85, 0.30, "High", "pick items from shelves to fill orders, scan and pack goods, move stock in a warehouse"),
    ("Medical Transcriptionist", 0.85, 0.05, 0.10, 0.02, 0.70, "High", "listen to recorded doctor notes and type them into patient records following templates"),
    ("Insurance Claims Processor", 0.85, 0.10, 0.25, 0.02, 0.85, "High", "check claim forms against policy rules, enter details, approve routine claims, flag exceptions"),
    ("Postal Sorter", 0.92, 0.02, 0.10, 0.70, 0.25, "High", "sort letters and parcels by destination, load mail onto routes, repetitive handling"),
    ("Fast Food Counter Attendant", 0.80, 0.05, 0.50, 0.40, 0.30, "High", "take food orders, prepare standard items, handle payments and keep the counter clean"),
    ("Legal Secretary", 0.75, 0.10, 0.40, 0.02, 0.55, "High", "type and format legal documents, manage a lawyer's diary, file papers, answer routine queries"),
    ("Machine Operator", 0.85, 0.05, 0.10, 0.70, 0.30, "High", "load material into factory machines, press start, monitor output, follow set procedures"),
    ("Translator", 0.50, 0.45, 0.30, 0.02, 0.50, "Medium", "convert written text between languages, keep meaning and tone, check terminology"),
    ("Pharmacy Technician", 0.65, 0.15, 0.45, 0.40, 0.55, "Medium", "count and label prescriptions, check stock, assist the pharmacist, handle customer questions"),
    ("Journalist", 0.40, 0.70, 0.55, 0.05, 0.45, "Medium", "find stories, interview people, verify facts, write and edit articles to deadline"),
    ("Retail Sales Associate", 0.55, 0.15, 0.80, 0.30, 0.30, "Medium", "help shoppers find products, restock shelves, operate the till, tidy the store"),
    ("Security Guard", 0.55, 0.10, 0.40, 0.55, 0.20, "Medium", "patrol premises, watch cameras, check visitors, respond to alarms and incidents"),
    ("Taxi Driver", 0.65, 0.10, 0.45, 0.75, 0.30, "Medium", "drive passengers to destinations in city traffic, navigate routes, handle payments and conversation"),
    ("Real Estate Agent", 0.35, 0.35, 0.85, 0.10, 0.40, "Low", "show properties to buyers, negotiate prices, advise clients, handle paperwork for sales"),
    ("Lawyer", 0.35, 0.60, 0.75, 0.02, 0.65, "Low", "advise clients, argue cases, negotiate settlements, draft complex legal strategy"),
    ("Chef", 0.45, 0.60, 0.45, 0.80, 0.20, "Medium", "plan menus, cook dishes to order, manage a kitchen team, keep food safe and consistent"),
    ("Hairdresser", 0.35, 0.55, 0.85, 0.80, 0.10, "Low", "cut and style hair, discuss looks with clients, work by hand in person at a salon"),
    ("Social Worker", 0.20, 0.50, 0.95, 0.15, 0.30, "Low", "support families in crisis, assess needs, connect people to services, make complex human judgements"),
    ("Pilot", 0.55, 0.30, 0.40, 0.50, 0.60, "Medium", "fly aircraft following procedures, monitor systems, communicate with air traffic control, handle emergencies"),
    ("Dentist", 0.25, 0.45, 0.85, 0.80, 0.40, "Low", "examine teeth, perform dental procedures by hand, explain treatment and reassure patients"),
    ("Surgeon", 0.20, 0.50, 0.60, 0.95, 0.50, "Low", "perform operations, make critical decisions under pressure, lead a surgical team"),
    ("Firefighter", 0.30, 0.35, 0.70, 0.95, 0.15, "Low", "respond to fires and emergencies, rescue people, operate equipment in dangerous unpredictable settings"),
    ("Architect", 0.25, 0.90, 0.60, 0.15, 0.55, "Low", "design buildings, balance beauty, cost and regulations, present concepts to clients"),
    ("Fashion Designer", 0.20, 0.95, 0.45, 0.30, 0.25, "Low", "sketch new clothing ranges, choose fabrics and trends, create original collections"),
]

FEATURES = ["routineness", "creativity", "social", "physical", "data_driven"]


def risk_rows() -> list[dict]:
    """The risk dataset as a list of dicts (title, the five scores, risk label, description)."""
    return [
        {
            "title": r[0],
            "routineness": r[1], "creativity": r[2], "social": r[3], "physical": r[4], "data_driven": r[5],
            "risk": r[6],
            "description": r[7],
        }
        for r in _ROWS
    ]
