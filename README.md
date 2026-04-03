# BehaviorBolts

RBT Supervision Plan & Audit Log tool designed for OIG compliance in ABA therapy settings.

## Features

### Supervision Management
- **Supervision Plans** — Create and track BCBA-to-RBT supervision plans with defined goals, methods, frequency, and required signatures
- **Supervision Session Logs** — Document each supervision encounter with direct observation notes, competency areas assessed, performance feedback, treatment integrity checks, and corrective actions
- **Supervision % Tracking** — Automatically calculates supervision percentage against BACB's minimum 5% requirement

### Client Training
- **Session Documentation** — Log every direct ABA therapy session with treatment goals addressed, interventions used, behavior data summaries, client response, and progress ratings
- **CPT Code Tracking** — Supports 97153 (adaptive behavior treatment by protocol) and 97155 (with protocol modification)
- **Medical Necessity Evidence** — Fields designed to document the clinical justification OIG auditors look for

### Parent / Caregiver Training
- **Caregiver Training Logs** — Document skills taught, training methods (BST, modeling, role-play), caregiver demonstration of competency, and competency ratings
- **CPT 97156 Support** — Family adaptive behavior treatment guidance documentation

### OIG Audit Compliance
- **Immutable Audit Trail** — Every create, update, and delete is logged with timestamp, user, before/after values, and IP address
- **Compliance Report** — Automated scan for issues OIG auditors flag:
  - Expired supervision plans
  - Missing signatures
  - Below-minimum supervision percentages
  - Unsigned session notes
  - Expired staff credentials
  - Over-authorization billing
- **Audit CSV Export** — One-click export of the full audit trail for auditor review
- **OIG Checklist** — Built-in reference for all audit areas

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python run.py
```

Visit `http://localhost:5000` in your browser.

## Setup Steps

1. **Add Staff** — Register BCBAs and RBTs with their credential info
2. **Add Clients** — Enter client demographics, diagnosis codes, and authorization details
3. **Create Supervision Plans** — Link a BCBA supervisor to an RBT for each client
4. **Log Sessions** — Record supervision, client training, and parent training sessions
5. **Review Compliance** — Check the compliance report regularly for audit readiness

## Tech Stack

- **Backend**: Python / Flask
- **Database**: SQLite (via Flask-SQLAlchemy)
- **Forms**: Flask-WTF / WTForms

## OIG Audit Areas Covered

| Area | What's Tracked |
|------|---------------|
| RBT Supervision | Plans, session logs, supervision %, signatures |
| Direct Observation | Observation type, setting, competency areas, feedback |
| Session Notes | Date, time, duration, goals, data, interventions, progress |
| Medical Necessity | Treatment goals, behavior data, progress toward goals |
| Parent Training | Skills taught, training methods, caregiver competency |
| Authorization | Authorized hours vs. billed hours per client |
| Credentials | Staff credential types, numbers, and expiry dates |
| Audit Trail | Immutable log of all record changes with before/after values |
