"""Curated roadmaps: civil, mechanical and electrical engineering, teaching and nursing.

Licensing differs by country, so these roadmaps tell the user to check their own
regulator (for example the Pakistan Engineering Council or Pakistan Nursing and
Midwifery Council in Pakistan, NCLEX-RN in the USA) instead of assuming one.
"""
from __future__ import annotations

from app.services.roadmap_fields import field

FIELDS: list[dict] = [
    field(
        "civil-engineering", "Civil engineering", ["Civil Engineer"],
        ["project management", "communication", "problem solving", "excel"],
        found=[
            "Refresh the core subjects: statics, mechanics of materials, fluid mechanics, soil mechanics and structural analysis",
            "Check your country's licensing route (for example PEC registration in Pakistan, or FE then PE exams in the USA) and its experience rules",
        ],
        c1=("Design software & drawings", [
            "Learn AutoCAD for plans and sections, and read structural and site drawings",
            "Learn a structural analysis tool (ETABS, SAP2000 or STAAD.Pro) on a small building model",
        ]),
        c2=("Codes, estimation & site practice", [
            "Learn the design codes used locally (e.g. ACI 318 / BCP, Eurocode or your national code) for beams, columns and slabs",
            "Learn quantity surveying, cost estimation and scheduling (Excel, Primavera P6 or MS Project)",
            "Learn site basics: safety (OSHA or local rules), quality control, concrete and soil testing",
        ]),
        project="Design a small two-storey building: loads, member sizes, drawings and a bill of quantities",
        capstone="Complete a site internship or volunteer project, keep a logbook of tasks and write a short technical report",
        interview=[
            "Prepare technical questions on load paths, bending moment diagrams, concrete mix and foundation types",
            "Prepare STAR stories on safety, teamwork on site and a design error you caught",
        ],
        creds=["Your national engineering council registration (e.g. PEC) or FE/PE (USA)", "AutoCAD and Revit certifications", "Primavera P6 or PMI CAPM for project work"],
    ),
    field(
        "mechanical-engineering", "Mechanical engineering", ["Mechanical Engineer"],
        ["problem solving", "communication", "project management"],
        found=[
            "Refresh the core subjects: thermodynamics, fluid mechanics, heat transfer, mechanics of materials and machine design",
            "Check your country's licensing route (for example PEC registration in Pakistan, or FE then PE in the USA)",
        ],
        c1=("CAD & design", [
            "Learn SolidWorks (or Fusion 360 / CATIA): parts, assemblies and engineering drawings with GD&T basics",
            "Design a small mechanism and check strength by hand calculation",
        ]),
        c2=("Analysis & manufacturing", [
            "Learn FEA basics (ANSYS or SolidWorks Simulation) and validate a result against hand calculations",
            "Learn manufacturing processes (machining, casting, welding, 3D printing) and tolerances",
            "Learn HVAC, power plant or maintenance basics depending on your target industry; add MATLAB or Python for calculations",
        ]),
        project="Design, analyse and document a complete small machine or fixture with drawings, a bill of materials and calculations",
        capstone="Build a prototype (3D print or workshop-made) or do an internship project, and write a test report",
        interview=[
            "Prepare technical questions on stress/strain, heat transfer, fits and tolerances and a thermodynamic cycle",
            "Prepare STAR stories about a design failure and what you changed",
        ],
        creds=["Your national engineering council registration or FE/PE (USA)", "Certified SolidWorks Associate (CSWA)", "Lean Six Sigma Yellow Belt"],
    ),
    field(
        "electrical-engineering", "Electrical engineering", ["Electrical Engineer"],
        ["problem solving", "communication", "python", "project management"],
        found=[
            "Refresh the core subjects: circuit analysis, electromagnetics, electrical machines, power systems and control",
            "Check your country's licensing route (for example PEC registration in Pakistan, or FE then PE in the USA)",
        ],
        c1=("Circuits & simulation", [
            "Use a circuit simulator (LTspice, Proteus or Multisim) to design and test amplifiers and power circuits",
            "Learn MATLAB/Simulink or Python for analysis and control basics",
        ]),
        c2=("Power, controls & safety", [
            "Learn power systems basics: single-line diagrams, load flow, protection and transformers",
            "Learn PLC programming (ladder logic) and industrial automation basics",
            "Learn electrical codes and safety rules used locally (e.g. NEC, IEC or national code) and read a panel schematic",
        ]),
        project="Design a small power-supply or motor-control system with a schematic, simulation and calculated protection ratings",
        capstone="Build and test it on a breadboard or PCB (or complete a site or industrial internship) and document the results",
        interview=[
            "Prepare technical questions on Kirchhoff's laws, three-phase power, transformers, motors and feedback control",
            "Prepare STAR stories on safety, troubleshooting a fault and working with a team",
        ],
        creds=["Your national engineering council registration or FE/PE (USA)", "PLC training (Siemens or Allen-Bradley basics)", "MATLAB Onramp (free)"],
    ),
    field(
        "teaching", "Teaching", ["Teacher"],
        ["communication", "leadership", "project management"],
        found=[
            "Check your country's teaching route and licence (for example B.Ed or a provincial test in Pakistan, PGCE in the UK, or a state licence in the USA)",
            "Choose your subject and age group, and read the curriculum or standards you would teach",
        ],
        c1=("Planning & classroom management", [
            "Write a unit plan with learning objectives, lessons and assessments using backward design",
            "Learn classroom-management methods (routines, positive reinforcement, handling disruption) and observe two real classes",
        ]),
        c2=("Teaching practice", [
            "Teach at least 3 practice lessons (peers, tutoring or volunteering) and get written feedback",
            "Learn assessment and feedback: rubrics, formative checks and how to support struggling learners",
            "Learn educational technology (Google Classroom, quiz tools) and inclusive teaching basics",
        ]),
        project="Prepare and deliver a full 2-week mini-unit with lesson plans, materials and an assessment",
        capstone="Compile a teaching portfolio: lesson plans, student work samples (anonymised), reflections and observer feedback",
        interview=[
            "Prepare a demo lesson (10-15 minutes) and answers on classroom management, differentiation and parent communication",
            "Be ready to describe how you would handle a disruptive student and a struggling learner",
        ],
        creds=["Your national teaching qualification or licence", "Google Certified Educator Level 1", "Coursera or edX teaching-methods courses"],
    ),
    field(
        "nursing", "Registered nursing", ["Registered Nurse"],
        ["communication", "problem solving", "critical thinking", "leadership"],
        found=[
            "Confirm your licensing route (for example the Pakistan Nursing and Midwifery Council registration in Pakistan, NCLEX-RN in the USA, or NMC in the UK) and exam rules",
            "Review core sciences: anatomy and physiology, pharmacology, microbiology and fundamentals of nursing",
        ],
        c1=("Clinical knowledge", [
            "Study medical-surgical nursing, the nursing process (assess, diagnose, plan, implement, evaluate) and care planning",
            "Practise medication calculations and the 'rights' of safe medication administration daily",
        ]),
        c2=("Exam & patient safety", [
            "Do timed practice questions every week (NCLEX-style or your licensing exam) and review the rationales",
            "Maintain current basic life support (BLS) certification and learn infection control and patient-safety goals",
            "Practise therapeutic communication, documentation and SBAR handover",
        ]),
        project="Write three detailed care plans from real or case-study patients, with prioritised problems and interventions",
        capstone="Complete a supervised clinical placement or volunteer shift and keep a reflective log of skills practised",
        interview=[
            "Prepare scenario answers on prioritising patients, handling a medication error and escalating a deteriorating patient",
            "Prepare STAR stories on teamwork, communication with families and working under pressure",
        ],
        creds=["Your national nursing registration or licensing exam", "BLS (American Heart Association or equivalent)", "Evidence-based practice resources (e.g. Cochrane summaries)"],
    ),
]
