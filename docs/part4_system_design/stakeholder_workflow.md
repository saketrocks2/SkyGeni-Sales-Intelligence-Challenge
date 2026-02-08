# Stakeholder Workflow (Phase 5)

## Who uses the system
- **CRO**: sees top 2 actions + revenue impact
- **RevOps**: investigates driver shifts and stage friction
- **Sales Managers**: apply playbooks to impacted segments

## Workflow
1) Daily alert arrives (high severity segments only).
2) RevOps reviews `alert_priority.csv` and driver narratives.
3) CRO reviews the executive summary and approves actions.
4) Sales managers execute playbook changes.
5) Experiment tracking validates lift.

## Decision Artifacts
- Executive Summary: `executive_summary.md`
- Driver Narratives: `outputs/driver_narratives.md`
- Playbook Actions: `outputs/playbook_actions.csv`
- Alert Priority: `outputs/alert_priority.csv`

## Cadence
- Daily: alert review and triage
- Weekly: segment-level wins/losses
- Monthly: full pipeline and win-rate review

## KPI Ownership
- CRO: win rate and revenue impact
- RevOps: process adherence and stage friction
- Sales Managers: playbook execution and deal progression
