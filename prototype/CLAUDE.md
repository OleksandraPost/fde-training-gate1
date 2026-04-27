# FNOL Claims Processing Agent - Builder Handoff

## System Purpose

This agent automates first-notice-of-loss (FNOL) claims intake, extraction, triage, policy validation, routing, and acknowledgement while maintaining strict delegation boundaries to ensure high-risk claims receive human oversight.

## Source Artefacts

This prototype implements the specification from:
- `../outputs/problem-statement.md`
- `../outputs/success-metrics.md`
- `../outputs/delegation-analysis.md`
- `../outputs/agent-specification.md`
- `../outputs/validation-design.md`
- `../outputs/assumptions-unknowns.md`

## Core Decision Rules

All decision logic is extracted from `agent-specification.md` and must trace back to that specification. No invented logic is permitted.

### Decision 1: Intake Validation

**Condition**: Raw FNOL text received
**Rule**:
- If `raw_text` is empty → FAILED_SAFE
- If `claimant_id` is missing → ESCALATED
- If valid → RECEIVED

**Source**: `agent-specification.md` § Decision Logic, Decision 1

### Decision 2: Field Extraction

**Condition**: Claim in RECEIVED state
**Rule**:
- Extract required fields via NLP: loss_type, policy_id, estimated_loss_amount, injury_reported, date_of_loss, loss_cause
- If any required field confidence <0.70 → ESCALATED with reason "Low extraction confidence"
- If all fields meet threshold → proceed to triage

**Source**: `agent-specification.md` § Decision Logic, Decision 2; § Required Extracted Fields

### Decision 3: Severity Triage

**Condition**: Extraction successful
**Rules** (in priority order):
1. If `injury_reported = TRUE` → severity = CRITICAL, ESCALATED with reason "Injury reported"
2. If `estimated_loss_amount > high_value_threshold[loss_type]` → severity = HIGH, ESCALATED with reason "High-value claim"
3. If `loss_type = LIABILITY` → ESCALATED with reason "Third-party liability claim"
4. If third-party liability indicator detected in text → ESCALATED
5. If `loss_type = COMMERCIAL` → ESCALATED with reason "Commercial claim"
6. If business interruption indicator detected → ESCALATED
7. If moderate amount ($1K - threshold) → severity = MEDIUM, proceed
8. If low amount (<$1K) → severity = LOW, proceed

**Indicators**:
- Third-party liability: "other driver", "pedestrian", "passenger", "hit someone", "someone else's property"
- Business interruption: "business closed", "lost revenue", "cannot operate", "business interruption", "lost income", "operational loss"

**Source**: `agent-specification.md` § Decision Logic, Decision 3

### Decision 4: Policy Coverage Validation

**Condition**: Triage complete, no escalation
**Rules**:
1. If policy not found → ESCALATED with reason "Policy not found"
2. If policy status ≠ ACTIVE → ESCALATED with reason "Policy status: [STATUS]"
3. If `loss_type` not in policy coverage_types → ESCALATED with reason "Loss type not covered"
4. If loss_cause matches any policy exclusion (substring match) → coverage_status = UNCLEAR, ESCALATED with reason "Possible exclusion match"
5. If all checks pass → coverage_status = COVERED, VALIDATED

**Exclusion Matching**:
- Use exact substring match (case-insensitive)
- Do NOT use fuzzy matching or semantic similarity
- When in doubt, escalate

**Source**: `agent-specification.md` § Decision Logic, Decision 4

### Decision 5: Adjuster Routing

**Condition**: Policy validated
**Rules**:
1. Query adjusters with matching specialization for `loss_type`
2. Filter adjusters where workload < `adjuster_workload_limit` AND available = True
3. If no eligible adjusters → ESCALATED with reason "No suitable adjuster available"
4. If multiple eligible adjusters → select adjuster with lowest workload
5. Assign claim → ROUTED

**Source**: `agent-specification.md` § Decision Logic, Decision 5

### Decision 6: Claimant Acknowledgement

**Condition**: Claim routed OR escalated
**Rules**:
- If routed → send "Routed claim" template with adjuster details
- If escalated → send "Escalated claim" template
- If email fails → try SMS (not implemented in prototype)
- If both fail → ESCALATED with reason "Acknowledgement delivery failed"
- If successful → ACKNOWLEDGED

**Templates**:
See `agent-specification.md` § Decision Logic, Decision 6 for exact message templates

**Source**: `agent-specification.md` § Decision Logic, Decision 6

## Hard Constraints

These constraints are enforced throughout the system and MUST NOT be violated:

1. **No autonomous coverage denial**: Agent MUST escalate when policy is inactive, not found, or coverage unclear
2. **No autonomous high-value routing**: Claims exceeding threshold MUST escalate
3. **No autonomous injury routing**: Any injury reported MUST escalate immediately
4. **Confidence threshold enforcement**: Required fields with confidence <0.70 MUST escalate
5. **System failure escalation**: If CRM, Policy, NLP unavailable → escalate, do not guess

**Source**: `agent-specification.md` § Scope (Does Not Do); § Escalation Triggers

## Thresholds (Configurable)

All thresholds stored in `config.json`:

| Threshold | Value | Source |
|---|---|---|
| Confidence threshold | 0.70 | `agent-specification.md` § Required Extracted Fields |
| High-value (AUTO) | $15,000 | `delegation-analysis.md` § High-Value Threshold Logic |
| High-value (PROPERTY) | $50,000 | `delegation-analysis.md` § High-Value Threshold Logic |
| High-value (MEDICAL) | $0 (any injury) | `delegation-analysis.md` § High-Value Threshold Logic |
| High-value (LIABILITY) | $0 (escalate all) | `delegation-analysis.md` § High-Value Threshold Logic |
| High-value (COMMERCIAL) | $25,000 | `delegation-analysis.md` § High-Value Threshold Logic |
| Adjuster workload limit | 20 claims | `success-metrics.md` § Initial Thresholds |

**Note**: All high-value thresholds are assumptions and must be validated with client

## Integration Points

### Mock Integrations (Prototype)

This prototype uses mock services. Production implementation must replace with actual integrations:

1. **NLP Extraction Service**
   - Mock: Pattern-matching extraction in `MockNLPService`
   - Production: Replace with actual NLP API call
   - Contract: See `agent-specification.md` § Integration Contracts, NLP Extraction Service

2. **Policy Administration System (SOAP)**
   - Mock: In-memory policy dictionary in `MockPolicyService`
   - Production: Replace with SOAP client
   - Contract: See `agent-specification.md` § Integration Contracts, Legacy Policy Administration System

3. **CRM API**
   - Mock: Static claimant and adjuster data in `MockCRMService`
   - Production: Replace with REST API calls
   - Contract: See `agent-specification.md` § Integration Contracts, CRM API

4. **Messaging Service**
   - Mock: Simulated acknowledgement (always succeeds)
   - Production: Replace with email/SMS API calls
   - Contract: See `agent-specification.md` § Integration Contracts, Messaging Service

5. **Document Management System**
   - Not implemented in prototype
   - Production: Add DMS storage for acknowledgements
   - Contract: See `agent-specification.md` § Integration Contracts, Document Management System

## Audit Logging

Every claim processing event is logged with:
- claim_id
- timestamp (ISO 8601)
- event (state transition)
- decision (human-readable decision)
- reason (justification)
- confidence_scores (all extracted fields)
- escalation_trigger (if escalated)
- assigned_adjuster_id (if routed)
- processing_duration_ms
- agent_version
- rules_version
- threshold_values (used for this claim)

**Schema**: See `agent-specification.md` § Observability, Audit Log Schema

## Traceability Rules

1. Every decision must trace to a specific rule in `agent-specification.md`
2. Every threshold must trace to configuration
3. Every escalation must include explicit reason
4. No invented logic permitted
5. When spec is ambiguous, escalate rather than guess

## Known Prototype Limitations

1. **Mock integrations**: All external services are simulated
2. **No retry logic**: Production must implement exponential backoff per spec
3. **No authentication**: Production must implement auth per spec
4. **No DMS storage**: Acknowledgements not persisted
5. **SMS fallback**: Not implemented (only email acknowledgement simulated)
6. **No concurrent processing**: Single-threaded prototype
7. **No monitoring dashboard**: Production requires real-time metrics
8. **Static configuration**: No hot-reload implemented
9. **No database**: Claims and audit logs stored in memory
10. **Simplified NLP**: Pattern-matching instead of actual ML model

## Extension Points for Production

1. **Add retry logic** with exponential backoff (see `agent-specification.md` § Error Handling)
2. **Add authentication** for all integrations (see `agent-specification.md` § Integration Contracts)
3. **Add monitoring** (see `agent-specification.md` § Observability)
4. **Add database** for claims persistence and audit log storage
5. **Add configuration service** for hot-reload of thresholds
6. **Add message queue** for scalable claim processing
7. **Add alerting** for stuck claims, SLA breaches, high escalation rate
8. **Add production NLP service** with confidence calibration
9. **Add DMS integration** for document storage
10. **Add validation tests** from `validation-design.md`

## How to Verify Correctness

To verify this prototype correctly implements the specification:

1. Run validation test cases from `validation-design.md` § Happy Path Test and § Edge Cases
2. Verify no high-value or injury claims are routed autonomously (check audit logs)
3. Verify low confidence claims escalate (check extraction confidence scores)
4. Verify exclusion matching triggers escalation (test with POL-111222 + sewer backup)
5. Verify policy not found escalates (test with invalid policy ID)
6. Verify decision trace includes all state transitions
7. Verify all escalations include explicit reason
8. Verify thresholds are configurable via `config.json`

## Stack Justification

**Backend**: Python 3
- Reason: Rapid prototyping, excellent libraries, readable decision logic
- Production consideration: Python acceptable for this workload (~300 FNOL/day)

**Web Framework**: Flask
- Reason: Lightweight, simple API endpoints, minimal boilerplate
- Production consideration: Consider FastAPI for better async support and automatic API docs

**Frontend**: Vanilla HTML/JavaScript
- Reason: No build step, simple UI, easy to understand
- Production consideration: Consider React/Vue for richer UI if needed

**Configuration**: JSON
- Reason: Human-readable, easy to parse, no external dependencies
- Production consideration: Consider config service or environment variables

## Testing Instructions

See `README.md` for how to run the prototype and test with example scenarios.
