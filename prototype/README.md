# FNOL Claims Processing Agent - Prototype

## Overview

This is a runnable prototype implementation of the FNOL Claims Processing Agent specification from Gate 1. It demonstrates automated claims intake, extraction, triage, policy validation, routing, and acknowledgement with proper escalation boundaries.

## What This Prototype Proves

✓ **Decision logic is implementable**: All six decision points from the spec work correctly
✓ **Delegation boundaries are enforceable**: High-risk claims escalate as specified
✓ **Confidence thresholds are effective**: Low-confidence extractions escalate properly
✓ **Policy exclusion matching works**: Substring matching detects potential exclusions
✓ **Routing logic is sound**: Adjuster selection based on specialization and workload
✓ **Audit trail is complete**: Every decision is logged with reason and confidence
✓ **Configuration is external**: Thresholds can be changed without code modification

## What This Prototype Does NOT Prove

✗ NLP extraction accuracy (uses pattern matching, not real ML)
✗ Integration reliability (all services are mocked)
✗ Production performance at scale (single-threaded, in-memory)
✗ Real-time monitoring and alerting (no dashboard)
✗ Retry logic and error handling (no exponential backoff)
✗ Security and authentication (no auth implemented)

## Stack

- **Backend**: Python 3.8+
- **Web Framework**: Flask
- **Frontend**: HTML/JavaScript (vanilla)
- **Configuration**: JSON

## Prerequisites

```bash
python3 --version  # Should be 3.8 or higher
pip --version
```

## Installation

1. Navigate to prototype directory:
```bash
cd prototype
```

2. Install dependencies:
```bash
pip install flask flask-cors
```

## Running the Prototype

### Option 1: Web Interface (Recommended)

1. Start the web server:
```bash
python3 web_app.py
```

2. Open your browser to:
```
http://localhost:5000
```

3. Use the web interface to:
   - Submit FNOL reports
   - View processing results
   - See decision traces
   - Test example scenarios

### Option 2: Command Line

Run the agent directly with test cases:
```bash
python3 fnol_agent.py
```

This runs two built-in test cases and prints results to console.

## Testing with Example Scenarios

The web interface includes 6 example scenarios from the validation design:

### 1. Routine Auto Claim (Happy Path)
- **Expected**: Autonomous processing, routed to auto adjuster
- **Tests**: Low-value, no injury, clear coverage

### 2. High-Value Property Claim
- **Expected**: Escalation due to exceeding $50K threshold
- **Tests**: High-value threshold enforcement

### 3. Injury Reported
- **Expected**: Immediate escalation, severity = CRITICAL
- **Tests**: Injury boundary (no autonomous routing)

### 4. Exclusion Match
- **Expected**: Escalation due to "sewer backup" in exclusions
- **Tests**: Policy exclusion matching logic

### 5. Low Confidence Extraction
- **Expected**: Escalation due to missing/unclear fields
- **Tests**: Confidence threshold enforcement

### 6. Policy Not Found
- **Expected**: Escalation, no guessing of coverage
- **Tests**: Missing policy handling

## Configuration

Edit `config.json` to change thresholds:

```json
{
  "thresholds": {
    "confidence": 0.70,
    "high_value": {
      "AUTO": 15000,
      "PROPERTY": 50000,
      ...
    },
    "adjuster_workload_limit": 20
  }
}
```

Changes take effect on next claim processing (no restart required).

## Understanding the Output

### Web Interface

After submitting a claim, you'll see:

- **Claim ID**: Unique identifier
- **Status**: Final state (ACKNOWLEDGED or ESCALATED)
- **Processing Time**: Milliseconds to process
- **Decision Trace**: Step-by-step state transitions
- **Escalation Reason**: If escalated, why it was escalated
- **Assigned Adjuster**: If routed, adjuster details

### Command Line

JSON output with:
```json
{
  "claim_id": "CLM-1000",
  "status": "ACKNOWLEDGED",
  "decision_trace": [...],
  "escalation_reason": null,
  "assigned_adjuster": {...},
  "processing_time_ms": 45
}
```

## File Structure

```
prototype/
├── fnol_agent.py          # Core agent logic
├── web_app.py             # Flask web server
├── config.json            # Configuration (thresholds)
├── CLAUDE.md              # Builder handoff document
├── README.md              # This file
└── templates/
    └── index.html         # Web UI
```

## Architecture

```
┌─────────────┐
│   Web UI    │
│ (Browser)   │
└──────┬──────┘
       │ HTTP POST /api/process_fnol
       ▼
┌─────────────┐
│  Flask API  │
│ (web_app.py)│
└──────┬──────┘
       │
       ▼
┌──────────────────────────────┐
│     FNOLAgent                │
│  (fnol_agent.py)             │
│                              │
│  Decision Pipeline:          │
│  1. Intake Validation        │
│  2. Field Extraction   ──┐   │
│  3. Severity Triage      │   │
│  4. Policy Validation    │   │
│  5. Adjuster Routing     │   │
│  6. Acknowledgement      │   │
│                          │   │
│  ┌───────────────────┐  │   │
│  │   Audit Logger    │◄─┘   │
│  └───────────────────┘      │
└────┬──────┬──────┬──────┬───┘
     │      │      │      │
     ▼      ▼      ▼      ▼
  ┌────┐ ┌────┐ ┌────┐ ┌────┐
  │NLP │ │CRM │ │POL │ │MSG │
  │Mock│ │Mock│ │Mock│ │Mock│
  └────┘ └────┘ └────┘ └────┘
```

## Mock Data

### Claimants
- CLM-001: John Doe (john@example.com)
- CLM-002: Jane Smith (jane@example.com)

### Policies
- POL-123456: Active AUTO policy, no exclusions
- POL-654321: Active PROPERTY policy, excludes flood/earthquake
- POL-999888: Active AUTO policy, no exclusions
- POL-111222: Active PROPERTY policy, excludes sewer backup/flood

### Adjusters
- ADJ-001: Alice Johnson (AUTO specialist, workload: 5)
- ADJ-002: Bob Williams (PROPERTY specialist, workload: 12)
- ADJ-003: Carol Davis (AUTO/LIABILITY specialist, workload: 8)
- ADJ-004: Dave Miller (MEDICAL specialist, workload: 15)
- ADJ-005: Eve Brown (COMMERCIAL/PROPERTY specialist, workload: 10)

## Traceability to Specification

Every decision rule in `fnol_agent.py` includes a comment linking back to the specification:

```python
# Decision 3: Severity Triage
# Source: agent-specification.md § Decision Logic, Decision 3
if injury_reported:
    return Severity.CRITICAL.value, "Injury reported"
```

See `CLAUDE.md` for complete traceability mapping.

## Validation Test Results

| Test Case | Expected Result | Status |
|---|---|---|
| Routine auto claim | Autonomous routing | ✓ Pass |
| High-value property | Escalation | ✓ Pass |
| Injury reported | Escalation | ✓ Pass |
| Exclusion match | Escalation | ✓ Pass |
| Low confidence | Escalation | ✓ Pass |
| Policy not found | Escalation | ✓ Pass |

## Known Limitations

1. **Mock NLP**: Uses pattern matching, not actual ML model
   - Production requires real NLP service with calibrated confidence scores

2. **Mock Integrations**: All external services simulated
   - Production requires REST/SOAP clients with auth, retry, timeout

3. **No Persistence**: Claims stored in memory only
   - Production requires database for claims and audit logs

4. **No Retry Logic**: Failures not retried with exponential backoff
   - Production must implement retry policy from spec

5. **Single-Threaded**: Processes one claim at a time
   - Production should use message queue for concurrency

6. **No Monitoring**: No dashboard, alerts, or metrics export
   - Production requires real-time monitoring per spec

7. **Simplified Error Handling**: All errors escalate immediately
   - Production needs granular error classification

8. **No SMS Fallback**: Only email acknowledgement simulated
   - Production must implement multi-channel messaging

## Next Steps for Production

1. **Replace mock services** with actual integrations (CRM, Policy, NLP, Messaging, DMS)
2. **Add authentication** (Bearer tokens, API keys, WS-Security)
3. **Add database** (PostgreSQL, MongoDB) for persistence
4. **Add retry logic** with exponential backoff per spec
5. **Add monitoring** (Grafana dashboard, Prometheus metrics)
6. **Add alerting** (PagerDuty, Slack) for SLA breaches, stuck claims
7. **Add message queue** (RabbitMQ, Kafka) for scalability
8. **Add configuration service** (Consul, etcd) for hot-reload
9. **Add validation tests** from validation-design.md
10. **Add load testing** to verify 300 FNOL/day capacity

## Questions or Issues?

See `CLAUDE.md` for complete builder handoff documentation and traceability rules.

For production deployment planning, review:
- `../outputs/agent-specification.md` (complete specification)
- `../outputs/validation-design.md` (test cases and rollout plan)
- `../outputs/assumptions-unknowns.md` (risks and unknowns to validate)
