# Drift Monitoring Spec

## Goal
Detect feature distribution shifts that could invalidate driver analysis.

## Metrics
- PSI (Population Stability Index) per feature
- Win rate drift by segment
- Pipeline mix shift by lead_source and industry

## Thresholds
- PSI < 0.1: stable
- PSI 0.1–0.25: moderate shift
- PSI > 0.25: significant drift (trigger review)

## Cadence
- Weekly drift checks
- Monthly baseline recalibration
