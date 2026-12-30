# Impact & Risk Scoring Model

ImpactScope evaluates file criticality across fan-in reach, cyclomatic complexity, outgoing coupling, import cycles, and change history.

## Martin Instability

`analyzer/coupling_auditor.py` computes `I = fan_out / (fan_in + fan_out)` to pinpoint volatile vs rigid modules.
