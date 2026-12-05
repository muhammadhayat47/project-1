"""Curated roadmaps: software, data, AI, security, IT infrastructure and QA."""
from __future__ import annotations

from app.services.roadmap_fields import field

FIELDS: list[dict] = [
    field(
        "software-engineering", "Software engineering", ["Software Engineer"],
        ["git", "python", "sql", "rest api", "docker", "ci/cd", "problem solving"],
        found=[
            "Pick one main language (Python, Java, JavaScript or C++) and finish its official tutorial or CS50x/CS50P",
            "Set up Git and GitHub: commits, branches, pull requests, and a clean README habit",
        ],
        c1=("Data structures & algorithms", [
            "Study arrays, hash maps, stacks/queues, linked lists, trees and graphs; implement each by hand",
            "Solve 3-4 easy/medium problems a week on LeetCode or the NeetCode 150 list and note the pattern each one uses",
            "Learn Big-O so you can explain the cost of your own code",
        ]),
        c2=("Real-world engineering", [
            "Learn SQL basics and one relational database (PostgreSQL or SQLite)",
            "Build and call a REST API; learn HTTP, JSON, status codes and authentication basics",
            "Write unit tests (pytest, JUnit or Jest) and learn to use a real debugger",
        ]),
        project="Build a small but complete app (e.g. an expense-tracker API with a database, tests and a Dockerfile) and deploy it",
        capstone="Add a second project with CI (GitHub Actions) running tests on every push, or fix a 'good first issue' bug in an open-source repo",
        interview=[
            "Practise explaining your approach out loud while solving problems; do 2 timed mock interviews",
            "Read the basics of system design (load balancers, caching, databases, queues) in the System Design Primer on GitHub",
        ],
        creds=["CS50x (Harvard, free)", "NeetCode 150 / LeetCode practice", "System Design Primer (GitHub)"],
    ),
    field(
        "frontend", "Frontend development", ["Frontend Developer"],
        ["html", "css", "javascript", "react", "typescript", "git", "figma"],
        found=[
            "Write semantic HTML and responsive CSS (Flexbox, Grid) using MDN as your reference",
            "Learn core JavaScript properly: scope, closures, promises/async-await, DOM events (javascript.info)",
        ],
        c1=("Modern JavaScript & React", [
            "Work through the official React docs (react.dev): components, props, state, effects",
            "Fetch data from a public API and handle loading and error states",
            "Learn Git branching and deploy a static site to Netlify or Vercel",
        ]),
        c2=("Production-grade frontend", [
            "Add TypeScript basics and a styling system (Tailwind CSS or a component library)",
            "Learn accessibility (keyboard navigation, ARIA, colour contrast) and audit with Lighthouse",
            "Learn routing, forms and state management (React Router, Context or Zustand)",
        ]),
        project="Rebuild a real site or a Frontend Mentor challenge as a responsive React app, deployed live",
        capstone="Build a data-driven dashboard or shop front end with search, filters, accessibility checks and tests (Vitest + React Testing Library)",
        interview=[
            "Prepare answers on the event loop, closures, CSS specificity, rendering and why React components re-render",
            "Practise a live-coding task: build a small component (autocomplete, tabs) in 45 minutes",
        ],
        creds=["MDN Web Docs", "javascript.info", "react.dev", "Frontend Mentor challenges"],
    ),
    field(
        "backend", "Backend development", ["Backend Developer"],
        ["python", "sql", "rest api", "docker", "postgresql", "fastapi", "git"],
        found=[
            "Choose one backend stack (Python + FastAPI/Django, Node + Express, or Java + Spring Boot) and finish its official tutorial",
            "Learn how the web works: HTTP methods, status codes, headers, cookies and JSON",
        ],
        c1=("APIs & databases", [
            "Design and build a CRUD REST API with validation and clear error responses",
            "Learn relational modelling and SQL joins; use PostgreSQL with migrations (Alembic or your stack's equivalent)",
            "Add authentication: password hashing and JWT or sessions",
        ]),
        c2=("Reliability & deployment", [
            "Write automated tests for your endpoints (pytest, JUnit or Jest)",
            "Containerise with Docker and run the API plus database with docker compose",
            "Learn caching (Redis), background jobs, logging and rate limiting basics",
        ]),
        project="Build a multi-user API (task manager or booking system) with auth, a database, tests and OpenAPI docs",
        capstone="Deploy it to a cloud host with CI/CD and monitoring, and write a one-page architecture note",
        interview=[
            "Prepare to explain indexing, transactions, REST vs GraphQL and how you would scale an API",
            "Practise one system-design question (URL shortener, rate limiter)",
        ],
        creds=["PostgreSQL official documentation", "Official FastAPI / Spring Boot / Express tutorials", "AWS Cloud Practitioner (optional)"],
    ),
    field(
        "full-stack", "Full-stack development", ["Full Stack Developer"],
        ["javascript", "react", "node.js", "sql", "rest api", "git", "docker"],
        found=[
            "Learn HTML, CSS and modern JavaScript fundamentals (MDN, javascript.info)",
            "Set up Git/GitHub and a local development environment with Node.js",
        ],
        c1=("Front end with React", [
            "Complete the React docs tutorial and build two small apps",
            "Learn client-side routing, forms and API calls with loading and error states",
        ]),
        c2=("Back end & database", [
            "Build a REST API with Node/Express (or FastAPI/Django) and a PostgreSQL or MongoDB database",
            "Implement authentication and protect routes on both client and server",
            "Learn environment variables, input validation and basic security (CORS, sanitising)",
        ]),
        project="Build a complete app (e.g. a job tracker) with login, CRUD, a database and a React UI",
        capstone="Deploy the full stack (frontend on Vercel/Netlify, API + database on Render, Railway or AWS) with Docker and automated tests",
        interview=[
            "Be ready to walk through one request from browser click to database and back, naming every layer",
            "Practise a take-home style task: a small CRUD feature end to end in 2-3 hours",
        ],
        creds=["The Odin Project (free)", "freeCodeCamp full-stack curriculum", "react.dev"],
    ),
    field(
        "mobile", "Mobile app development", ["Mobile App Developer"],
        ["git", "rest api", "problem solving", "ui/ux design"],
        found=[
            "Pick ONE platform: Flutter (Dart), Kotlin (Android) or Swift (iOS), and finish its official codelabs/tutorial",
            "Install the emulator/simulator tooling and run a hello-world app on a real phone",
        ],
        c1=("UI & app architecture", [
            "Build screens with layouts, navigation, lists and forms",
            "Learn state management and a clean architecture (MVVM, Provider or Riverpod)",
        ]),
        c2=("Data, networking & release", [
            "Call a REST API, parse JSON and cache data locally (SQLite, Room or Hive)",
            "Add authentication (e.g. Firebase Auth) and push notifications",
            "Learn app signing, store listing requirements and testing on several screen sizes",
        ]),
        project="Build a complete app (habit tracker or notes with sync) with local storage and an API",
        capstone="Publish an app to Google Play (one-time developer fee) or TestFlight, with screenshots and a short demo video",
        interview=[
            "Prepare to explain the app lifecycle, state management, async/threading and memory leaks on your platform",
            "Walk through your published app's architecture and the trade-offs you made",
        ],
        creds=["Official Flutter / Android (Jetpack Compose) / Swift tutorials", "Google Play Console developer account"],
    ),
    field(
        "game-development", "Game development", ["Game Developer"],
        ["c#", "c++", "git", "problem solving"],
        found=[
            "Choose an engine (Unity with C#, Unreal, or Godot) and complete its official beginner pathway",
            "Learn the game loop, vectors, collisions and basic game maths",
        ],
        c1=("Gameplay programming", [
            "Clone a simple 2D game (Pong, Breakout, Flappy Bird) from start to finish",
            "Implement player controls, enemy AI (state machines) and scoring/UI",
        ]),
        c2=("Polish & performance", [
            "Add animation, audio and particle effects, and learn level-design basics",
            "Profile frame rate and fix common problems (object pooling, draw calls)",
            "Use Git (with Git LFS) for assets and version control",
        ]),
        project="Finish a small game in a 48-72 hour game jam on itch.io",
        capstone="Build a polished vertical-slice game with a playable build, trailer and devlog on itch.io",
        interview=[
            "Prepare to discuss your game's systems (physics, AI, input) and one performance problem you solved",
            "Practise vector maths and basic algorithm questions",
        ],
        creds=["Unity Learn (free)", "Godot and Unreal official documentation", "itch.io game jams"],
    ),
    field(
        "embedded", "Embedded systems", ["Embedded Systems Engineer"],
        ["c", "c++", "git", "problem solving"],
        found=[
            "Master C: pointers, memory, bit manipulation and structs (K&R or a university C course)",
            "Get a board (Arduino, ESP32 or STM32 Nucleo) and blink an LED, first with a library then with registers/HAL",
        ],
        c1=("Peripherals & protocols", [
            "Use GPIO, timers, interrupts and the ADC on your board",
            "Implement UART, I2C and SPI communication with a sensor",
        ]),
        c2=("RTOS & debugging", [
            "Learn an RTOS (FreeRTOS): tasks, queues and semaphores",
            "Use a debugger (GDB/OpenOCD) and a logic analyser or oscilloscope to find bugs",
            "Read a datasheet and write a driver for a new sensor",
        ]),
        project="Build a sensor-based device (weather station or data logger) with a display",
        capstone="Make a networked project (ESP32 + MQTT) with power management and documented schematics on GitHub",
        interview=[
            "Prepare for questions on volatile, interrupts, memory layout, endianness and bit operations",
            "Be ready to explain how you debugged a firmware or hardware issue",
        ],
        creds=["FreeRTOS documentation", "STM32 / ESP-IDF official guides", "Embedded Systems - Shape the World (UT Austin, edX)"],
    ),
    field(
        "blockchain", "Blockchain development", ["Blockchain Developer"],
        ["javascript", "solidity", "git", "problem solving"],
        found=[
            "Learn how blockchains work: blocks, consensus, wallets, gas and the EVM",
            "Strengthen JavaScript/TypeScript and Git fundamentals",
        ],
        c1=("Solidity & smart contracts", [
            "Learn Solidity with CryptoZombies and the official Solidity docs",
            "Write and test contracts locally with Hardhat or Foundry",
        ]),
        c2=("Security & dApps", [
            "Study common vulnerabilities (reentrancy, access control, overflow) with Ethernaut",
            "Use OpenZeppelin libraries and build a front end with ethers.js or viem and a wallet",
        ]),
        project="Build and test an ERC-20 or NFT contract and deploy it to a testnet such as Sepolia",
        capstone="Build a full dApp (staking or voting) with tests, a security checklist and a verified contract on a block explorer",
        interview=[
            "Be ready to explain gas optimisation, reentrancy and how ERC standards work",
            "Read one public audit report and summarise its findings",
        ],
        creds=["CryptoZombies", "Ethernaut (OpenZeppelin)", "Hardhat and Foundry documentation"],
    ),
    field(
        "data-science", "Data science", ["Data Scientist", "Statistician", "Research Scientist"],
        ["python", "pandas", "numpy", "statistics", "machine learning", "sql", "data visualization"],
        found=[
            "Learn Python for data work: pandas, NumPy and Jupyter notebooks",
            "Refresh statistics: distributions, hypothesis tests, confidence intervals and regression",
        ],
        c1=("Data wrangling & exploration", [
            "Clean and explore 2-3 real datasets (Kaggle, UCI, data.gov) and document your findings",
            "Learn SQL joins and window functions for pulling data",
            "Practise visualisation with matplotlib/seaborn or Plotly",
        ]),
        c2=("Machine learning", [
            "Take the Machine Learning Specialization (or an equivalent) and finish its labs",
            "Train and evaluate models with scikit-learn: cross-validation, metrics, overfitting",
            "Learn feature engineering and how to explain a model (feature importance, SHAP)",
        ]),
        project="Predict an outcome from a real dataset (churn or house prices) with a clear problem statement and evaluation",
        capstone="Build an end-to-end project: data, model, then a simple Streamlit app, with a README stating the business impact",
        interview=[
            "Prepare to explain bias/variance, precision/recall, regularisation and A/B test design",
            "Practise SQL questions and a take-home style analysis",
        ],
        creds=["Machine Learning Specialization (DeepLearning.AI)", "Kaggle Learn (free)", "Statistics with Python (Coursera)"],
    ),
    field(
        "data-analysis", "Data analysis & BI", ["Data Analyst", "Business Intelligence Analyst"],
        ["sql", "excel", "power bi", "data analysis", "statistics", "data visualization"],
        found=[
            "Master Excel: lookups, pivot tables, conditional logic and data cleaning",
            "Learn SQL SELECT, WHERE, GROUP BY and joins on a practice database",
        ],
        c1=("SQL & analysis", [
            "Practise SQL daily (window functions, CTEs) on SQLZoo, Mode or StrataScratch",
            "Learn descriptive statistics and how to spot insights and outliers",
        ]),
        c2=("Dashboards & storytelling", [
            "Learn Power BI or Tableau: data model, measures (DAX) and interactive dashboards",
            "Practise presenting findings: one insight, one chart, one recommendation",
        ]),
        project="Analyse a public dataset and publish a dashboard that answers three business questions",
        capstone="Build a second dashboard for a business case (sales, HR or marketing) with the data-cleaning steps documented",
        interview=[
            "Prepare for SQL tests and case questions such as 'sales dropped 10%, how do you investigate?'",
            "Rehearse a 5-minute walkthrough of your dashboard",
        ],
        creds=["Google Data Analytics Certificate", "Microsoft PL-300 (Power BI Data Analyst)", "Tableau free training videos"],
    ),
    field(
        "data-engineering", "Data engineering", ["Data Engineer"],
        ["python", "sql", "airflow", "spark", "docker", "aws", "kafka"],
        found=[
            "Get strong in SQL (joins, window functions) and Python scripting",
            "Learn the Linux command line, Git and Docker basics",
        ],
        c1=("Warehousing & pipelines", [
            "Learn data modelling (star schema) and a warehouse (BigQuery, Snowflake or Redshift free tiers)",
            "Build an ETL/ELT pipeline in Python and orchestrate it with Airflow",
            "Transform data with dbt and add data-quality tests",
        ]),
        c2=("Big data & streaming", [
            "Learn Spark (PySpark) for large transformations",
            "Understand streaming with Kafka: topics, producers and consumers",
            "Work with a cloud object store (S3 or GCS) and file formats like Parquet",
        ]),
        project="Build a pipeline that ingests a public API daily into a warehouse and exposes a clean table",
        capstone="Add orchestration, tests, monitoring and a dashboard on top, all in Docker and documented",
        interview=[
            "Prepare for SQL tests, data-modelling questions and 'design a pipeline for X' discussions",
            "Be ready to explain batch vs streaming and how you handle late or duplicate data",
        ],
        creds=["Data Engineering Zoomcamp (DataTalks.Club, free)", "AWS Certified Data Engineer - Associate", "dbt Fundamentals (free)"],
    ),
    field(
        "machine-learning-ai", "Machine learning & AI engineering", ["Machine Learning Engineer", "AI Engineer"],
        ["python", "machine learning", "deep learning", "pytorch", "docker", "llm", "statistics"],
        found=[
            "Strengthen Python, NumPy/pandas and the linear algebra and probability behind ML",
            "Complete a core ML course (Machine Learning Specialization or fast.ai Practical Deep Learning)",
        ],
        c1=("Model building", [
            "Train models with scikit-learn and PyTorch and track your experiments",
            "Study neural networks, CNNs and transformers at a practical level",
        ]),
        c2=("Shipping ML & LLM apps", [
            "Serve a model behind an API (FastAPI) in a Docker container",
            "Build an LLM app with retrieval (RAG): embeddings, a vector store, prompt design and a simple evaluation set",
            "Learn MLOps basics: model versioning, monitoring and data drift",
        ]),
        project="Fine-tune or train a model on a real dataset and deploy it as an API with a simple front end",
        capstone="Build a RAG or agent-style application with an evaluation set that measures answer quality, and write up what failed",
        interview=[
            "Prepare to explain training vs inference cost, evaluation metrics, overfitting and RAG/prompt failure modes",
            "Practise Python coding and one ML system-design question",
        ],
        creds=["Machine Learning / Deep Learning Specializations (DeepLearning.AI)", "fast.ai Practical Deep Learning", "Hugging Face course (free)"],
    ),
    field(
        "business-analysis", "Business & systems analysis", ["Business Analyst", "Systems Analyst"],
        ["sql", "excel", "data analysis", "stakeholder management", "communication", "power bi"],
        found=[
            "Learn the BA toolkit: requirements, user stories, acceptance criteria, process maps (BPMN) and use cases",
            "Learn basic SQL and Excel analysis so you can check numbers yourself",
        ],
        c1=("Requirements & modelling", [
            "Practise eliciting requirements by interviewing a real person about a process and documenting it",
            "Draw as-is and to-be process maps and write 10 user stories with acceptance criteria",
        ]),
        c2=("Analysis & delivery", [
            "Learn Jira/Confluence and how Agile (Scrum) teams use backlog refinement",
            "Build a small dashboard (Power BI or Excel) that tracks a KPI",
            "Learn stakeholder communication: workshops, prioritisation (MoSCoW) and status updates",
        ]),
        project="Write a complete requirements pack (BRD or user-story backlog + process map) for a real problem, e.g. a campus service",
        capstone="Add a data-backed business case: costs, benefits and a recommendation on one slide deck",
        interview=[
            "Prepare STAR stories on a conflict between stakeholders and on a requirement that changed",
            "Practise a case: 'customers abandon checkout, how do you find the cause?'",
        ],
        creds=["IIBA ECBA (entry-level certification)", "Google Data Analytics Certificate", "BABOK Guide overview (IIBA)"],
    ),
    field(
        "cybersecurity", "Cybersecurity (analyst, engineer, manager)",
        ["Cybersecurity Analyst", "Security Engineer", "Information Security Manager"],
        ["sql", "git", "docker", "problem solving", "aws", "python"],
        found=[
            "Learn networking basics (TCP/IP, DNS, HTTP, firewalls) and the Linux command line",
            "Learn the CIA triad, common attacks and the OWASP Top 10",
        ],
        c1=("Defensive fundamentals", [
            "Work through TryHackMe's beginner and SOC Level 1 paths",
            "Learn log analysis and a SIEM (Splunk free or Elastic) to spot suspicious activity",
        ]),
        c2=("Security in practice", [
            "Learn vulnerability scanning (Nmap, Nessus or OpenVAS) and how to write a finding with fix advice",
            "Learn identity and access management, encryption basics and incident response steps (NIST framework)",
            "Practise scripting in Python or Bash to automate repetitive checks",
        ]),
        project="Set up a home lab (virtual machines), attack it ethically, then detect and document your own attack in logs",
        capstone="Write a professional security report (scope, findings, risk ratings, remediation) on your lab or a CTF",
        interview=[
            "Prepare to explain how you would respond to a phishing email, a ransomware alert and a suspicious login",
            "Be ready to describe a CTF or lab you did and what you learned",
        ],
        creds=["CompTIA Security+", "TryHackMe (SOC Level 1)", "Google Cybersecurity Certificate", "CISSP needs 5 years of experience: plan it later for manager roles"],
    ),
    field(
        "penetration-testing", "Penetration testing", ["Penetration Tester"],
        ["python", "problem solving", "git"],
        found=[
            "Learn networking, Linux and Windows fundamentals, and basic Python/Bash scripting",
            "Understand the OWASP Top 10 and the stages of a pentest (recon, scanning, exploitation, reporting)",
        ],
        c1=("Web & network testing", [
            "Practise on PortSwigger Web Security Academy (free) and Burp Suite Community",
            "Learn Nmap, Metasploit basics and common service misconfigurations",
        ]),
        c2=("Labs & methodology", [
            "Solve beginner machines on TryHackMe and Hack The Box and write a walkthrough for each",
            "Learn privilege escalation on Linux and Windows and basic Active Directory attacks",
            "Learn legal and ethical rules: scope, rules of engagement and responsible disclosure",
        ]),
        project="Complete 10 labs or machines and publish clear write-ups (never test systems you do not have permission for)",
        capstone="Write a full pentest-style report for a vulnerable app (e.g. OWASP Juice Shop) with severity ratings and fixes",
        interview=[
            "Prepare to walk through your methodology and explain XSS, SQL injection and SSRF, with fixes",
            "Be ready for a practical technical exercise on a test machine",
        ],
        creds=["PortSwigger Web Security Academy (free)", "TryHackMe / Hack The Box", "CompTIA PenTest+ or eJPT (entry-level)", "OSCP is a later, harder goal"],
    ),
    field(
        "it-support", "IT support", ["IT Support Specialist", "Technical Support Engineer"],
        ["communication", "problem solving", "excel"],
        found=[
            "Learn PC hardware, Windows and macOS basics, and common networking (IP, DNS, DHCP, Wi-Fi)",
            "Set up a virtual machine lab and practise installing and troubleshooting operating systems",
        ],
        c1=("Troubleshooting skills", [
            "Learn a repeatable troubleshooting method and practise on common issues (no internet, slow PC, printer, password reset)",
            "Learn Active Directory and Microsoft 365 user administration basics",
        ]),
        c2=("Service desk practice", [
            "Learn how ticketing tools work (Jira Service Management, Zendesk or Freshdesk) and write clear tickets",
            "Learn ITIL 4 basics: incidents, problems, changes and SLAs",
            "Practise explaining fixes to non-technical users in plain language",
        ]),
        project="Build and document a small office network lab (router, users, shared folder, printer) and write 10 troubleshooting guides",
        capstone="Publish a knowledge base of your guides, or volunteer as IT support for a small organisation to get real tickets",
        interview=[
            "Prepare scenario answers: 'a user cannot log in', 'the network is down for one person', 'angry customer'",
            "Practise explaining a technical fix to a non-technical person",
        ],
        creds=["CompTIA A+", "Google IT Support Certificate", "ITIL 4 Foundation"],
    ),
    field(
        "sysadmin-network", "Systems & network administration", ["Systems Administrator", "Network Engineer"],
        ["problem solving", "python", "git"],
        found=[
            "Learn Linux administration (users, permissions, services, networking) and Windows Server basics",
            "Learn the OSI model, IP addressing and subnetting until you can do it by hand",
        ],
        c1=("Core infrastructure", [
            "Practise routing, switching, VLANs and ACLs in Cisco Packet Tracer or GNS3",
            "Learn Active Directory, DNS and DHCP and set them up in a virtual lab",
        ]),
        c2=("Operations & automation", [
            "Learn scripting (Bash, PowerShell) and automate user creation and backups",
            "Learn monitoring (Zabbix, Nagios or Prometheus), backups and a patching routine",
            "Learn basic virtualisation (Proxmox, VMware or Hyper-V) and cloud networking concepts",
        ]),
        project="Build a small enterprise network lab: two sites, VLANs, DHCP/DNS, a domain controller and monitoring",
        capstone="Document the lab with a network diagram, runbooks and a disaster-recovery test",
        interview=[
            "Prepare to troubleshoot out loud: 'users cannot reach a server, what do you check first?'",
            "Be ready for subnetting, VLAN, routing protocol and Linux permissions questions",
        ],
        creds=["Cisco CCNA", "CompTIA Network+ / Server+", "Red Hat RHCSA (Linux)", "Microsoft AZ-800 (Windows Server hybrid)"],
    ),
    field(
        "database-administration", "Database administration", ["Database Administrator"],
        ["sql", "postgresql", "python", "problem solving"],
        found=[
            "Get strong in SQL (joins, subqueries, window functions) and relational design/normalisation",
            "Install PostgreSQL or SQL Server and learn its tools (psql or SSMS)",
        ],
        c1=("Administration", [
            "Learn users and roles, permissions, and connection security",
            "Practise backup and restore (full and point-in-time recovery) and test restoring them",
        ]),
        c2=("Performance & reliability", [
            "Learn indexes and reading query plans (EXPLAIN ANALYZE); fix three slow queries",
            "Learn replication, high availability and monitoring (pg_stat views, alerts)",
            "Learn automation with scripts and basic cloud databases (RDS or Cloud SQL)",
        ]),
        project="Take a sample database (e.g. Pagila or AdventureWorks), tune it and document each change with before/after timings",
        capstone="Build a documented setup with a primary and replica, automated backups and a tested recovery procedure",
        interview=[
            "Prepare to explain indexes, locking, transactions/isolation levels and how you would recover from data loss",
            "Practise reading an execution plan and explaining a fix",
        ],
        creds=["PostgreSQL official documentation", "Microsoft DP-300 (Azure Database Administrator)", "Oracle or MySQL certifications if your target employers use them"],
    ),
    field(
        "it-management", "IT management", ["IT Manager"],
        ["project management", "communication", "leadership", "stakeholder management", "excel"],
        found=[
            "Map the main parts of IT operations: infrastructure, security, support, vendors and budgets",
            "Learn ITIL 4 basics and how service-level agreements work",
        ],
        c1=("Managing technology", [
            "Learn IT budgeting and how to write a business case for a tool or upgrade",
            "Learn vendor and contract management, and basic risk and security governance (ISO 27001 overview)",
        ]),
        c2=("Managing people & delivery", [
            "Learn project and Agile delivery basics and how to prioritise a backlog of requests",
            "Practise one-to-ones, giving feedback and running a team meeting",
            "Learn how to report to non-technical executives using a few clear KPIs",
        ]),
        project="Produce an IT improvement plan for a small organisation: current state, risks, a 12-month roadmap and a budget",
        capstone="Present the plan to a mentor or in a mock executive meeting and incorporate their feedback",
        interview=[
            "Prepare STAR stories on leading a team through an outage and on a budget trade-off",
            "Be ready to explain how you would build a team's priorities when everything is urgent",
        ],
        creds=["ITIL 4 Foundation", "PMI CAPM or PMP (PMP needs experience)", "CompTIA Project+"],
    ),
    field(
        "cloud-devops", "Cloud & DevOps", ["Cloud Engineer", "DevOps Engineer", "Site Reliability Engineer"],
        ["docker", "kubernetes", "ci/cd", "aws", "terraform", "git", "python"],
        found=[
            "Get comfortable with Linux, the command line, networking basics and Git",
            "Learn core cloud ideas on one provider (AWS, Azure or GCP): compute, storage, networking and IAM",
        ],
        c1=("Containers & CI/CD", [
            "Learn Docker and write Dockerfiles for two apps; run them with docker compose",
            "Build a CI/CD pipeline (GitHub Actions) that tests, builds and deploys",
            "Learn a scripting language (Bash and Python) to automate tasks",
        ]),
        c2=("Infrastructure as code & orchestration", [
            "Learn Terraform and provision a VPC, a server and a database as code",
            "Learn Kubernetes basics: pods, deployments, services and a managed cluster",
            "Add monitoring and alerting (Prometheus + Grafana or CloudWatch) and learn basic SRE ideas (SLOs, incident response)",
        ]),
        project="Deploy a web app to the cloud with Terraform, a container pipeline and monitoring dashboards",
        capstone="Add zero-downtime deployments, secrets management and a written runbook for an incident",
        interview=[
            "Prepare to explain how you would design a CI/CD pipeline and troubleshoot a failing deployment",
            "Be ready for Linux, networking and Kubernetes troubleshooting questions",
        ],
        creds=["AWS Cloud Practitioner then Solutions Architect Associate", "HashiCorp Terraform Associate", "CKA / CKAD (Kubernetes)", "KodeKloud / Linux Foundation courses"],
    ),
    field(
        "cloud-architecture", "Cloud & solutions architecture", ["Cloud Architect", "Solutions Architect"],
        ["aws", "azure", "gcp", "terraform", "docker", "communication"],
        found=[
            "Learn core services on one cloud (compute, storage, networking, IAM, databases) to Associate level",
            "Learn the well-architected pillars (reliability, security, cost, performance, operations)",
        ],
        c1=("Design patterns", [
            "Study multi-tier, serverless, event-driven and microservice architectures and when to use each",
            "Learn high availability, disaster recovery and cost estimation for real workloads",
        ]),
        c2=("Security, migration & communication", [
            "Learn network design (VPCs, subnets, peering) and security (least privilege, encryption)",
            "Learn migration strategies (rehost, replatform, refactor) and Infrastructure as Code with Terraform",
            "Practise explaining a design to technical and non-technical audiences with clear diagrams",
        ]),
        project="Design and build a highly available 3-tier app on the cloud and draw its architecture diagram with cost estimate",
        capstone="Write an architecture decision record for two alternative designs, comparing cost, risk and trade-offs",
        interview=[
            "Prepare to whiteboard a design for a given requirement and defend each trade-off",
            "Be ready to size, secure and cost a system when asked",
        ],
        creds=["AWS Solutions Architect Associate then Professional", "Azure AZ-305 or Google Professional Cloud Architect", "HashiCorp Terraform Associate"],
    ),
    field(
        "quality-assurance", "Quality assurance & testing", ["QA Engineer"],
        ["sql", "git", "rest api", "problem solving", "agile", "python"],
        found=[
            "Learn testing fundamentals: test levels, test design (boundary values, equivalence classes) and bug reporting",
            "Learn Git, basic SQL and how Agile teams work",
        ],
        c1=("Manual & API testing", [
            "Write test cases and a test plan for a real app and log clear bug reports",
            "Test APIs with Postman and learn to read HTTP requests and responses",
        ]),
        c2=("Test automation", [
            "Learn one language (Python or JavaScript) and automate UI tests with Playwright or Selenium",
            "Add API tests and run them in a CI pipeline (GitHub Actions)",
            "Learn basics of performance testing (JMeter or k6) and accessibility checks",
        ]),
        project="Build an automated test suite (UI + API) for a public demo site such as saucedemo.com",
        capstone="Add a CI pipeline that runs your tests on every push and produces a readable report",
        interview=[
            "Prepare to explain how you would test a login page, an elevator or an ATM",
            "Be ready to discuss flaky tests, test pyramid and what you automate vs test by hand",
        ],
        creds=["ISTQB Foundation Level", "Test Automation University (free)", "Playwright / Selenium official docs"],
    ),
]
