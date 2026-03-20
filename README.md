# GuardianOps — AI-Assisted Safety Review & Enforcement Console

GuardianOps is a Streamlit-based internal safety operations prototype designed to support the detection, prioritisation, review, and enforcement of risky content and accounts.

The product simulates how Trust & Safety teams can combine AI-assisted signals, human review workflows, operational metrics, and policy controls to improve moderation quality and efficiency at scale.

## Problem

Safety teams reviewing harmful content and bad actors often face:
- high review volumes
- inconsistent enforcement decisions
- limited visibility into model confidence
- difficulty balancing safety coverage with false positives
- operational challenges when policy thresholds change

GuardianOps was designed as a product prototype to address these workflow and decisioning problems.

## Target Users

- Safety Reviewers
- Operations Leads
- Policy Specialists
- Product Managers

## Key Features

### 1. Operations Dashboard
- total flagged cases
- pending review volume
- escalated cases
- high-risk case count
- average review time
- false positive rate

### 2. Review Queue
- filterable queue for flagged content and accounts
- prioritisation by risk, status, category, region, and content type

### 3. Case Review Console
- detailed case review screen
- AI recommendation and confidence
- reviewer actions: Approve, Restrict, Escalate, Suspend
- reviewer notes
- persistent case updates

### 4. Audit Log / Review History
- traceable review actions
- reviewer accountability
- timestamped moderation history

### 5. Threshold Simulator
- test moderation thresholds
- compare manual review load, precision, and recall
- explore tradeoffs between stricter and looser enforcement

### 6. Policy Impact Simulator
- simulate policy threshold changes
- estimate impact on auto-actions, manual reviews, false positives, and false negatives

### 7. Analytics
- moderation outcome distribution
- backlog by priority
- review time by category
- AI vs human agreement rate
- escalation rate

## Product Thinking Behind the Prototype

GuardianOps was designed to demonstrate:
- AI + human-in-the-loop moderation workflows
- policy-to-product translation
- risk-based prioritisation
- enforcement decisioning
- governance and auditability
- tradeoffs between safety coverage, operational efficiency, and user impact

## Tech Stack

- Python
- Streamlit
- Pandas
- Plotly

## Project Structure

```text
guardianops/
├── app.py
├── data/
│   ├── cases.csv
│   └── audit_log.csv
├── pages/
│   ├── 1_Review_Queue.py
│   ├── 2_Case_Review.py
│   ├── 3_Threshold_Simulator.py
│   ├── 4_Analytics.py
│   └── 5_Policy_Impact_Simulator.py
├── utils/
│   ├── data_loader.py
│   └── metrics.py
├── requirements.txt
└── README.md