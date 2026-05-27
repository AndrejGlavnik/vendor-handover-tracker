# Vendor Handover Tracker

Project-management tracker for analytics vendor handovers, access gaps, dependencies, risks and next actions.

This repo is built for the kind of messy transition work that often sits between agencies, internal teams, data owners, BI developers and business stakeholders. It turns handover uncertainty into a visible operating register.

## Problem

Analytics handovers fail when ownership is vague:

- access is missing or undocumented
- data pipelines have unnamed owners
- dependencies live in email threads
- risks are discussed but not tracked
- agencies and internal teams use different definitions of "done"

## What It Does

Run the sample:

```bash
python scripts/build_handover_report.py \
  --input data/handover_items.csv \
  --today 2026-05-27 \
  --out reports/generated_handover_report.md
```

The tracker flags:

- overdue handover items
- due-soon actions
- missing internal or vendor owners
- open access gaps
- high-risk workstreams
- blocked items without clear dependencies
- missing next actions

## Business Value

The project gives stakeholders a shared view of handover health:

- what is blocked
- who owns the next move
- which risks need escalation
- what can be accepted as complete
- what needs documentation before the vendor exits

That reduces hidden operational risk during analytics platform transitions, agency changes or dashboard ownership moves.

## Tech Stack

- Python
- pandas
- CSV templates
- Markdown reports
- pytest

## Screenshots

![Vendor handover tracker preview](screenshots/handover-preview.svg)

## Why This Matters

Analytics delivery is not only about building dashboards. It is also about making sure the handover is survivable after the project team leaves. This repo shows how I structure that operational layer: simple enough for stakeholders, precise enough to drive follow-up.

## What I Would Improve Next

- Add Asana/Jira import and export examples.
- Add access matrix by platform and role.
- Add RACI view for internal, vendor and agency owners.
- Add Streamlit interface for weekly handover meetings.
- Add automated weekly status email draft generation.

## License

MIT
