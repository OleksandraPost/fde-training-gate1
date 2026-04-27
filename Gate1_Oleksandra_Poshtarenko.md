# Gate 1 — Oleksandra Poshtarenko

## FNOL Claims Processing Agent Specification

---

## 1. Problem Statement & Success Metrics

### Problem Statement

The claims team processes approximately **300 first-notice-of-loss (FNOL) reports per day**. Each report arrives as unstructured text through email, phone transcript, or web form and must be triaged by severity, validated against policy coverage, routed to the correct adjuster, and acknowledged to the claimant within a **2-hour SLA**.

From the claimant’s perspective, the current process creates uncertainty at the moment of loss. A claimant needs timely confirmation that their report has been received, understood, and routed to the right person. With a current **31% SLA breach rate**, nearly one in three claimants may not receive timely acknowledgement, increasing anxiety, follow-up contacts, and loss of trust.

From the claims specialist’s perspective, the workload is operating beyond sustainable capacity. With **300 reports per day** handled by **12 specialists**, each specialist processes around **25 FNOLs per day**. At an average handling time of **22 minutes per claim**, this equals approximately **550 minutes, or 9.2 hours of work per specialist per day**, before breaks, complex cases, rework, or demand spikes. This indicates that SLA breaches are structural, not occasional.

From the business perspective, the current manual process is not meeting operational expectations. Routing error rate is **18%**, meaning approximately **54 claims per day** may be routed incorrectly. Those errors create rework, delay adjuster assignment, and increase the risk that claimants receive slow or inconsistent service. The process also depends heavily on manual interpretation of unstructured data and navigation across a modern CRM, a legacy SOAP-based policy administration system, and a document management system.

The core problem is a capacity-constrained, decision-heavy workflow that requires high-speed, high-accuracy decisions from unstructured inputs across fragmented systems. The agentic solution should automate routine, low-risk FNOL handling where decision rules are clear, while preserving human oversight for high-value, ambiguous, incomplete, or coverage-sensitive claims.

---

### Success Metrics

| Metric | Baseline | Target | Measurement Method | Why It Matters |
|---|---:|---:|---|---|
| FNOL acknowledgement SLA breach rate | 31% | <10% within 3 months | % of FNOLs acknowledged within 2 hours of received timestamp | Measures claimant experience and operational reliability |
| Routing error rate | 18% | <5% within 3 months | % of claims reassigned after initial routing within defined review window | Measures decision quality and downstream rework |
| Average human handling time per routine FNOL | 22 minutes | <5 minutes of human time for routine eligible cases | Time-motion sample or workflow timestamps | Measures capacity relief for claims specialists |
| Autonomous processing rate for low-risk claims | 0% current | 50–70% after pilot, subject to validation | % of FNOLs completed without human intervention, excluding escalated cases | Measures automation value without forcing unsafe automation |
| High-risk claim escalation reliability | Unknown | 100% of high-value, injury, ambiguous coverage, or low-confidence claims escalated | Audit of escalation triggers against claim sample | Ensures automation does not cross human-judgment boundaries |
| Claimant acknowledgement delivery logging | Unknown | 100% of acknowledgements logged or manually assigned | Audit log / CRM / DMS record check | Prevents silent SLA failure |

---

### Guardrail Metrics

| Guardrail | Target |
|---|---:|
| No autonomous denial of coverage | 0 cases |
| No autonomous routing of high-value or injury claims | 0 cases |
| Policy system failure fallback | 100% escalated, not guessed |
| Low-confidence extraction handling | 100% escalated when required field confidence <0.70 |
| Audit completeness | 100% of decisions logged with timestamp, reason, confidence, and system version |

---

### Initial Thresholds

The following thresholds are assumptions, not scenario facts, and must be validated with the client.

| Threshold | Initial Value | Reason |
|---|---:|---|
| Low extraction confidence | <0.70 | Below this, extracted fields are not reliable enough for automated flow |
| High-value claim | Claim-type specific; see Delegation Analysis | High-value thresholds vary by claim type and must be validated |
| Adjuster workload limit | 20 open claims | Placeholder capacity limit requiring CRM/workforce validation |
| Routine autonomous claim | Active policy, clear coverage, no injury, not high-value, extraction confidence ≥0.70 | Defines low-risk automation boundary |

**Configuration Management**:
- Thresholds stored in environment variables or configuration service
- No code changes required to update thresholds
- Changes take effect on next claim processing (no restart required)
- Configuration changes must be logged in audit trail with timestamp and operator

---

### Operational Monitoring Metrics

These metrics should be monitored via a real-time dashboard refreshed every minute.

| Metric | Calculation | Target | Alert |
|---|---|---:|---|
| SLA Compliance Rate | Claims acknowledged within 2 hours / total claims | >90% | <85% for any 1-hour window |
| Routing Accuracy | Claims not reassigned after routing / total routed claims | >95% | <90% for any 1-hour window |
| Escalation Rate | Claims escalated / total claims | 10–20% | >30% for any 1-hour window |
| Processing Time | Time from RECEIVED → ACKNOWLEDGED, excluding escalated claims | P95 <10 minutes | P95 >15 minutes for any 1-hour window |
| API Availability | Successful API calls / total API calls per endpoint | >99% | <95% for any 5-minute window or >10 consecutive failures |
| NLP Extraction Confidence | Average confidence across extracted fields | >0.80 | <0.70 for any 1-hour window |

---

### Failure Detection Signals

| Failure Signal | Condition | Action | Prevents |
|---|---|---|---|
| Claims stuck in RECEIVED | Claim in RECEIVED state >30 minutes | Alert system admin and escalate claim with reason “Processing timeout” | Claims lost in queue and undetected SLA breaches |
| SLA breach | Claim not acknowledged within 2 hours | Alert Claims Manager and escalate claim as high priority | SLA violations remaining unresolved |
| High escalation rate | Escalation rate >30% for any 1-hour window | Alert system admin; check NLP and Policy Admin health | Systemic issues causing mass escalation |
| API degradation | API response time >5 seconds or error rate >10% for 5 minutes | Alert system admin and notify integration owner | Slow/failing APIs blocking claim processing |
| NLP extraction drift | Average NLP confidence <0.70 for 1 hour | Alert data science team; investigate drift or data quality | Silent model degradation causing accuracy loss |

---

## 2. Delegation Analysis

The FNOL process consists of multiple decision points with varying levels of risk, ambiguity, and accountability. Delegation is defined based on:

- Clarity of rules
- Risk of incorrect decision
- Need for human judgment
- Regulatory or financial exposure

---

### Process Breakdown & Delegation

| Step | Description | Delegation Type | Rationale |
|---|---|---|---|
| 1. Ingest FNOL | Receive raw claim from email, transcript, or web form | Fully Agentic | Deterministic ingestion and storage; no decision risk |
| 2. Extract structured data | Extract loss type, estimated amount, policy ID, injury flag | Agent-led with guardrails | NLP introduces uncertainty; confidence threshold required |
| 3. Triage severity | Classify claim severity based on extracted fields | Agent-led with guardrails | Rule-based but depends on extraction accuracy |
| 4. Validate policy coverage | Check policy status, coverage type, exclusions | Agent-led with escalation | Requires correct interpretation of exclusions; risk of misclassification |
| 5. Assign adjuster | Route claim to appropriate adjuster | Agent-led with guardrails | Based on specialization and workload rules; wrong routing creates rework |
| 6. Send acknowledgment | Notify claimant of receipt and status | Fully Agentic | Template-driven communication; low risk |
| 7. Escalation handling | Route to human for complex cases | Human-led | Requires judgment, interpretation, or exception handling |

---

### Fully Agentic: Safe to Automate

The following steps can be automated without prior human approval:

- FNOL ingestion
- Claim record creation
- Acknowledgment message generation and delivery
- Logging, monitoring, and audit tracking

These are safe because they are deterministic, do not require interpretation, and are recoverable if something fails.

---

### Agent-Led with Guardrails

These steps are automated only when clear conditions are met.

#### Extraction + Triage

Allowed when:

- All required fields are present
- Confidence is ≥0.70 for each required field

#### Policy Validation

Allowed when:

- Policy status = ACTIVE
- Coverage type clearly matches loss type
- No exclusions are triggered

#### Routing

Allowed when:

- Valid adjuster with matching specialization exists
- Adjuster workload is below threshold
- No escalation condition is triggered

These steps are guarded because they depend on data quality and can propagate errors downstream if the input is wrong.

---

### Human-Led: Mandatory Escalation

The agent must not proceed autonomously in the following cases.

| Condition | Reason |
|---|---|
| High-value claim | Financial risk, potential fraud, negotiation complexity |
| Injury reported | Legal and medical implications |
| Policy not found | Requires investigation and correction |
| Coverage unclear, such as exclusion match | Requires interpretation of policy language |
| Low extraction confidence <0.70 | Unreliable input data |
| System failure: CRM, Policy API, or NLP unavailable | Prevents incomplete or incorrect decisions |
| No suitable adjuster available | Requires manual prioritization or override |

---

### Expected Delegation Outcome

| Category | Expected Share | Notes |
|---|---:|---|
| Fully automated routine FNOL | 50–70% | Subject to validation of NLP and policy clarity |
| Agent-assisted partial automation | 10–20% | Cases where some steps succeed, others escalate |
| Human-led complex cases | 20–30% | High-value, ambiguous, injury, or failure scenarios |

---

### Accountability Model

| Decision | Owner |
|---|---|
| Automated ingestion and acknowledgement | System |
| Extraction above confidence threshold | System, validated by threshold |
| Clear policy validation | System |
| Clear routing decision | System |
| Any escalated case | Human specialist |
| Final claim interpretation in ambiguous scenarios | Human |

---

### High-Value Threshold Logic

High-value escalation should not use one universal threshold across all claim types. The threshold should depend on the claim category because financial exposure and complexity differ between auto, property, medical, liability, and commercial claims.

Initial threshold model:

| Claim Type | Initial High-Value Threshold | Status |
|---|---:|---|
| Auto | >$10,000–$15,000 | Assumption |
| Property | >$25,000–$50,000 | Assumption |
| Medical / injury-related | Any injury reported | Human-led by default |
| Liability | Any third-party liability indicator | Human-led by default |
| Commercial / business loss | >$25,000 or business interruption mentioned | Assumption |

Rule:

The agent must compare `estimated_loss_amount` against the threshold for the extracted `loss_type`.

If `loss_type` is unclear or confidence <0.70, the claim must be escalated.

These thresholds are not scenario facts. They must be validated against the insurer’s internal claims authority matrix, risk policy, and historical claim severity distribution.

---

## 3. Agent Specification

### Purpose

The FNOL agent ingests unstructured first-notice-of-loss reports, extracts required claim fields, triages severity, validates policy coverage, routes eligible routine claims to the correct adjuster, acknowledges the claimant within SLA, and escalates high-risk or ambiguous claims to human specialists.

---

### Scope

The agent handles:

- FNOL intake from email, phone transcript, and web form sources
- Extraction of structured claim data from unstructured text
- Claim severity triage
- Policy coverage validation
- Adjuster routing for routine eligible claims
- Claimant acknowledgement
- Human escalation for high-risk, ambiguous, incomplete, or system-failure cases
- Audit logging and monitoring

The agent does not:

- Make final decisions on coverage denial
- Make autonomous decisions on injury claims
- Make autonomous decisions on high-value claims
- Override policy system data
- Guess missing policy information
- Route claims when required system data is unavailable
- Replace fraud investigation or claim adjudication

---

### Core Entities

#### Claim

| Field | Type | Required | Description |
|---|---|---:|---|
| claim_id | string | yes | Unique claim identifier |
| source | enum | yes | EMAIL, PHONE_TRANSCRIPT, WEB_FORM |
| raw_text | string | yes | Original FNOL text |
| received_timestamp | datetime | yes | Time FNOL entered the system |
| claimant_id | string | yes | CRM claimant identifier |
| policy_id | string | conditional | Extracted or provided policy reference |
| loss_type | enum | yes | AUTO, PROPERTY, MEDICAL, LIABILITY, COMMERCIAL, OTHER |
| estimated_loss_amount | number | conditional | Estimated loss in USD |
| injury_reported | boolean | yes | Whether injury is mentioned |
| severity | enum | yes | LOW, MEDIUM, HIGH, CRITICAL |
| coverage_status | enum | yes | COVERED, NOT_COVERED, UNCLEAR, UNKNOWN |
| assigned_adjuster_id | string | conditional | Adjuster assigned to claim |
| status | enum | yes | Current claim state |

#### Policy

| Field | Type | Description |
|---|---|---|
| policy_id | string | Policy identifier |
| status | enum | ACTIVE, LAPSED, CANCELLED |
| coverage_types | list | Covered loss categories |
| exclusions | list | Policy exclusions |
| effective_date | date | Coverage start |
| expiry_date | date | Coverage end |

#### Adjuster

| Field | Type | Description |
|---|---|---|
| adjuster_id | string | Unique adjuster identifier |
| specialization | list | AUTO, PROPERTY, MEDICAL, LIABILITY, COMMERCIAL |
| current_workload | integer | Number of active assigned claims |
| availability_status | enum | AVAILABLE, AT_CAPACITY, OUT_OF_OFFICE |

---

### Claim State Model

```text
RECEIVED
  → TRIAGED
  → VALIDATED
  → ROUTED
  → ACKNOWLEDGED

RECEIVED / TRIAGED / VALIDATED
  → ESCALATED

Any state
  → FAILED_SAFE
```

#### State Definitions

| State | Created When |
|---|---|
| RECEIVED | Raw FNOL is accepted from source channel |
| TRIAGED | Required fields are extracted with confidence ≥0.70 and severity is assigned |
| VALIDATED | Policy is found, active, and coverage is clearly confirmed |
| ROUTED | Suitable adjuster is assigned successfully |
| ACKNOWLEDGED | Claimant acknowledgement is sent and logged |
| ESCALATED | Human review is required |
| FAILED_SAFE | System cannot continue safely due to critical failure |

#### Invalid Transitions

- Cannot move to TRIAGED if required extraction confidence is below 0.70.
- Cannot move to VALIDATED if policy is not found, inactive, or coverage is unclear.
- Cannot move to ROUTED if claim is high-value, injury-related, ambiguous, or no adjuster is available.
- Cannot move to ACKNOWLEDGED unless either:
  - claim is routed successfully, or
  - claim is escalated and an “under review” acknowledgement is sent.
- Cannot automatically return from ESCALATED to automated flow without human correction or approval.

---

### Required Extracted Fields

| Field | Confidence Required | Escalation if Missing / Low Confidence |
|---|---:|---|
| loss_type | ≥0.70 | yes |
| policy_id | ≥0.70 | yes |
| estimated_loss_amount | ≥0.70 unless not stated | yes, if needed for threshold |
| injury_reported | ≥0.70 | yes |
| date_of_loss | ≥0.70 | yes, required for policy validation |
| loss_cause | ≥0.70 | yes, if confidence <0.70, escalate for exclusion matching |

**Notes**: 
- If `date_of_loss` is not explicitly stated in FNOL text, use `received_timestamp` as fallback and log assumption
- If `estimated_loss_amount` is genuinely not mentioned, mark as NULL with confidence 1.0 rather than guessing
- `loss_cause` is used for policy exclusion matching (e.g., "collision", "fire", "flood", "sewer backup")

If any required field confidence is below 0.70, the claim must be escalated with reason: **Low extraction confidence**.

---

### Decision Logic

#### Decision 1 — Intake Validation

Input:

- `source`
- `raw_text`
- `received_timestamp`
- `claimant_id`

Rules:

- If `raw_text` is empty, reject input and alert source system.
- If `claimant_id` is missing, escalate.
- If `received_timestamp` is missing, use system receipt time and log assumption.

Output:

- Valid intake → RECEIVED
- Invalid intake → FAILED_SAFE or ESCALATED

#### Decision 2 — Field Extraction

Input:

- `raw_text`

Rules:

- Extract loss type, estimated loss amount, policy ID, and injury flag.
- Record confidence for each field.
- If required field confidence <0.70, escalate.

Output:

- Successful extraction → proceed to triage
- Low confidence → ESCALATED

#### Decision 3 — Severity Triage

Input:

- `loss_type`
- `estimated_loss_amount`
- `injury_reported`

**Indicator Definitions**:

- **Third-party liability indicator**: Text contains "other driver", "pedestrian", "passenger", "hit someone", "someone else's property" OR `loss_type = LIABILITY`
- **Business interruption indicator**: Text contains "business closed", "lost revenue", "cannot operate", "business interruption", "lost income", "operational loss"
- **Moderate amount**: $1,000 ≤ `estimated_loss_amount` < claim-type-specific high-value threshold
- **Low value**: `estimated_loss_amount` < $1,000

Rules:

- If `injury_reported = TRUE`, severity = CRITICAL and escalate.
- If claim-type threshold is exceeded, severity = HIGH and escalate.
- If amount is moderate and below threshold, severity = MEDIUM.
- If low value and no complexity signals, severity = LOW.

Claim-type threshold logic:

- AUTO: escalate if `estimated_loss_amount > auto_high_value_threshold`
- PROPERTY: escalate if `estimated_loss_amount > property_high_value_threshold`
- MEDICAL: escalate if `injury_reported = TRUE`
- LIABILITY: escalate if third-party liability indicator exists
- COMMERCIAL: escalate if business interruption or commercial loss indicator exists

Output:

- Routine severity → TRIAGED
- High-risk severity → ESCALATED

#### Decision 4 — Policy Coverage Validation

Input:

- `policy_id`
- `loss_type`
- date of loss
- policy status
- coverage types
- exclusions

Rules:

- If policy not found, escalate.
- If policy status is LAPSED or CANCELLED, escalate; do not deny autonomously.
- If loss type clearly covered and no exclusions match, set `coverage_status = COVERED`.
- If exclusion may apply, set `coverage_status = UNCLEAR` and escalate.
- If coverage type does not match, escalate; do not deny autonomously.

**Exclusion Matching Logic**:

- Extract loss cause from NLP output (e.g., "flood", "fire", "sewer backup", "earthquake")
- Compare loss cause against Policy.exclusions list using exact substring match
- If loss cause appears in any exclusion text → `coverage_status = UNCLEAR`, escalate
- If loss cause confidence <0.70 → escalate with reason "unclear loss cause"
- Do NOT use fuzzy matching or semantic similarity
- Do NOT attempt to interpret policy language autonomously
- When in doubt, escalate

Output:

- Clear coverage → VALIDATED
- Unclear, missing, or inactive policy → ESCALATED

#### Decision 5 — Adjuster Routing

Input:

- `loss_type`
- `severity`
- `coverage_status`
- adjuster specialization
- adjuster workload
- adjuster availability

Rules:

- Only route if `status = VALIDATED`.
- Select adjuster with matching specialization.
- Exclude adjusters with `availability_status != AVAILABLE`.
- Exclude adjusters at or above workload limit.
- If multiple eligible adjusters exist, choose lowest workload.
- If no eligible adjuster exists, escalate to Claims Manager.

Output:

- Adjuster assigned → ROUTED
- No suitable adjuster → ESCALATED

#### Decision 6 — Claimant Acknowledgement

Input:

- claimant contact details
- `claim_id`
- routed or escalated status

Rules:

- If claim is routed, send acknowledgement with assigned adjuster details.
- If claim is escalated, send “under review” acknowledgement.
- If email fails, attempt SMS if available.
- If both fail, escalate for manual acknowledgement.
- Acknowledgement must be logged.

**Message Templates**:

Routed claim:
```
Subject: Claim [claim_id] Received

Your claim has been received and assigned to [adjuster_name] from our [specialization] team.

Claim Reference: [claim_id]
Date Received: [received_timestamp]
Assigned Adjuster: [adjuster_name]

Your adjuster will contact you within 2 business days. If you have urgent questions, please reference your claim number.

Thank you,
Claims Team
```

Escalated claim:
```
Subject: Claim [claim_id] Under Review

Your claim has been received and is currently under review by our specialist team.

Claim Reference: [claim_id]
Date Received: [received_timestamp]

We will contact you within 2 business days with next steps. Please reference your claim number in any correspondence.

Thank you,
Claims Team
```

Output:

- Acknowledgement sent → ACKNOWLEDGED
- Delivery failure → ESCALATED

---

### Escalation Triggers

| Trigger | Escalation Owner | Context Passed |
|---|---|---|
| High-value threshold exceeded | Senior Claims Specialist | raw text, extracted amount, loss type, threshold |
| Injury reported | Senior Claims Specialist | injury text, claimant details, policy ID |
| Low extraction confidence | Claims Specialist | raw text, extracted fields, confidence scores |
| Policy not found | Claims Specialist | extracted policy ID, claimant ID, raw text |
| Coverage unclear or exclusion matched | Claims Specialist | policy details, exclusion text, loss description |
| No suitable adjuster | Claims Manager | claim details, adjuster workloads |
| Any critical system unavailable | Claims Specialist / System Admin | failure logs, claim context |
| Acknowledgement delivery failed | Claims Specialist | contact details, attempted channels |

---

### Integration Contracts

#### CRM API

Purpose:

- Create claim record
- Retrieve claimant data
- Query adjuster availability
- Assign adjuster

| Operation | Method | Endpoint | Timeout | Retry | Fallback |
|---|---|---|---|---|---|
| Create claim | POST | `/claims` | 5s | 3 retries | escalate + local backup |
| Get claimant | GET | `/claimants/{id}` | 5s | 3 retries | escalate |
| Get adjusters | GET | `/adjusters?specialization={type}` | 5s | 3 retries | escalate |
| Assign adjuster | PATCH | `/claims/{claim_id}` | 5s | 3 retries | escalate to Claims Manager |

**Authentication**:
- Type: Bearer token (OAuth2 or API key)
- Credential source: Environment variable `CRM_API_TOKEN`
- Header: `Authorization: Bearer ${CRM_API_TOKEN}`

**Request/Response Schemas**:

**POST /claims** (Create claim):
```json
Request:
{
  "claimant_id": "string",
  "source": "EMAIL | PHONE_TRANSCRIPT | WEB_FORM",
  "raw_text": "string",
  "received_timestamp": "ISO 8601",
  "extracted_fields": {
    "loss_type": "string",
    "estimated_loss_amount": "number",
    "policy_id": "string",
    "injury_reported": "boolean"
  }
}

Response (success):
{
  "claim_id": "string",
  "status": "RECEIVED",
  "created_at": "ISO 8601"
}

Response (error):
{
  "error_code": "INVALID_CLAIMANT | MISSING_FIELD | SYSTEM_ERROR",
  "message": "string",
  "field": "string (optional)"
}
```

**GET /claimants/{id}** (Retrieve claimant):
```json
Response (success):
{
  "claimant_id": "string",
  "name": "string",
  "email": "string",
  "phone": "string",
  "preferred_contact": "EMAIL | SMS | PHONE"
}

Response (error):
{
  "error_code": "CLAIMANT_NOT_FOUND",
  "message": "string"
}
```

**GET /adjusters?specialization={type}** (Query adjusters):
```json
Response (success):
{
  "adjusters": [
    {
      "adjuster_id": "string",
      "name": "string",
      "specialization": ["AUTO", "PROPERTY", "MEDICAL", "LIABILITY", "COMMERCIAL"],
      "current_workload": "integer",
      "availability_status": "AVAILABLE | AT_CAPACITY | OUT_OF_OFFICE"
    }
  ]
}

Response (error):
{
  "error_code": "INVALID_SPECIALIZATION | SYSTEM_ERROR",
  "message": "string"
}
```

**PATCH /claims/{claim_id}** (Assign adjuster):
```json
Request:
{
  "assigned_adjuster_id": "string",
  "status": "ROUTED"
}

Response (success):
{
  "claim_id": "string",
  "assigned_adjuster_id": "string",
  "status": "ROUTED",
  "updated_at": "ISO 8601"
}

Response (error):
{
  "error_code": "CLAIM_NOT_FOUND | ADJUSTER_NOT_FOUND | ADJUSTER_UNAVAILABLE",
  "message": "string"
}
```

#### Legacy Policy Administration System

Purpose:

- Validate policy existence, status, coverage, and exclusions

| Field | Value |
|---|---|
| Protocol | SOAP |
| Operation | GetPolicyDetails |
| Auth | Basic Auth or WS-Security token — assumption |
| Timeout | 10s |
| Retry | 3 retries with exponential backoff |
| Fallback | Escalate for manual policy validation |

Request:

```xml
<GetPolicyDetails>
  <PolicyID>string</PolicyID>
  <DateOfLoss>YYYY-MM-DD</DateOfLoss>
</GetPolicyDetails>
```

Expected response:

```xml
<Policy>
  <PolicyID>string</PolicyID>
  <Status>ACTIVE | LAPSED | CANCELLED</Status>
  <CoverageTypes>
    <Type>string</Type>
  </CoverageTypes>
  <Exclusions>
    <Exclusion>string</Exclusion>
  </Exclusions>
  <EffectiveDate>YYYY-MM-DD</EffectiveDate>
  <ExpiryDate>YYYY-MM-DD</ExpiryDate>
</Policy>
```

**Note**: `DateOfLoss` is required to verify the loss occurred within the policy's effective period.

If SOAP fault `PolicyNotFound` occurs, the agent must escalate and must not infer coverage.

#### Document Management System

Purpose:

- Store acknowledgement and claim-related generated documents

| Operation | Method | Endpoint | Timeout | Retry | Fallback |
|---|---|---|---|---|---|
| Store acknowledgement | POST | `/documents` | 5s | 3 retries | queue for later sync; non-blocking |

DMS failure must not block claimant acknowledgement if the message was delivered.

**Authentication**:
- Type: API key
- Credential source: Environment variable `DMS_API_KEY`
- Header: `X-API-Key: ${DMS_API_KEY}`

**Request/Response Schemas**:

**POST /documents** (Store document):
```json
Request:
{
  "claim_id": "string",
  "document_type": "ACKNOWLEDGEMENT | ESCALATION_NOTICE",
  "content": "string (base64 encoded or plain text)",
  "content_type": "text/plain | text/html | application/pdf",
  "filename": "string",
  "metadata": {
    "sent_at": "ISO 8601",
    "recipient": "string",
    "channel": "EMAIL | SMS"
  }
}

Response (success):
{
  "document_id": "string",
  "claim_id": "string",
  "stored_at": "ISO 8601"
}

Response (error):
{
  "error_code": "INVALID_CONTENT | STORAGE_FAILED | SYSTEM_ERROR",
  "message": "string"
}
```

#### Messaging Service

Purpose:

- Deliver claimant acknowledgement

| Operation | Method | Endpoint | Timeout | Retry | Fallback |
|---|---|---|---|---|---|
| Send email | POST | `/email/send` | 5s | 3 retries | try SMS |
| Send SMS | POST | `/sms/send` | 5s | 3 retries | escalate for manual acknowledgement |

If both email and SMS fail, the claim must be escalated for manual contact.

**Authentication**:
- Type: API key
- Credential source: Environment variable `MESSAGING_API_KEY`
- Header: `X-API-Key: ${MESSAGING_API_KEY}`

**Request/Response Schemas**:

**POST /email/send** (Send email):
```json
Request:
{
  "to": "string (email address)",
  "subject": "string",
  "body": "string (plain text or HTML)",
  "claim_id": "string",
  "template_id": "ROUTED_CLAIM | ESCALATED_CLAIM (optional)"
}

Response (success):
{
  "message_id": "string",
  "status": "SENT | QUEUED",
  "sent_at": "ISO 8601"
}

Response (error):
{
  "error_code": "INVALID_EMAIL | DELIVERY_FAILED | SYSTEM_ERROR",
  "message": "string"
}
```

**POST /sms/send** (Send SMS):
```json
Request:
{
  "to": "string (phone number in E.164 format)",
  "body": "string (max 160 characters)",
  "claim_id": "string"
}

Response (success):
{
  "message_id": "string",
  "status": "SENT | QUEUED",
  "sent_at": "ISO 8601"
}

Response (error):
{
  "error_code": "INVALID_PHONE | DELIVERY_FAILED | SYSTEM_ERROR",
  "message": "string"
}
```

#### NLP Extraction Service

Purpose:

- Extract structured claim fields from unstructured FNOL text

Status:

- Assumption, because scenario states the company has no AI infrastructure today.

| Operation | Method | Endpoint | Timeout | Retry | Fallback |
|---|---|---|---|---|---|
| Extract claim fields | POST | `/extract` | 8s | 2 retries | escalate for manual extraction |

**Authentication**:
- Type: Bearer token or API key
- Credential source: Environment variable `NLP_API_TOKEN`
- Header: `Authorization: Bearer ${NLP_API_TOKEN}`

Request:

```json
{
  "text": "raw FNOL text",
  "extract_fields": [
    "loss_type",
    "estimated_loss_amount",
    "policy_id",
    "injury_reported",
    "date_of_loss",
    "loss_cause"
  ]
}
```

Response:

```json
{
  "extractions": {
    "loss_type": {"value": "AUTO", "confidence": 0.95},
    "estimated_loss_amount": {"value": 4500, "confidence": 0.90},
    "policy_id": {"value": "POL-123456", "confidence": 0.98},
    "injury_reported": {"value": false, "confidence": 0.99},
    "date_of_loss": {"value": "2026-04-27", "confidence": 0.85},
    "loss_cause": {"value": "rear-end collision", "confidence": 0.88}
  }
}
```

**Note**: `loss_cause` is used for exclusion matching in policy validation (e.g., "flood", "fire", "sewer backup", "earthquake", "collision").

---

### Error Handling

**Retry Policy**:
- Initial retry delay: 1 second
- Exponential backoff multiplier: 2x
- Maximum retry delay: 8 seconds
- Jitter: ±20% random variation to prevent thundering herd
- Example retry sequence: 1s → 2s → 4s

| Error | Agent Response |
|---|---|
| CRM unavailable | Retry 3 times with exponential backoff, store locally if possible, escalate |
| Policy system unavailable | Retry 3 times with exponential backoff, escalate for manual validation |
| NLP unavailable | Retry 2 times with exponential backoff, escalate for manual extraction |
| Low extraction confidence | Escalate immediately (no retry) |
| Policy not found | Escalate immediately (no retry) |
| Coverage unclear | Escalate immediately (no retry) |
| No adjuster available | Escalate to Claims Manager immediately (no retry) |
| Acknowledgement failed | Retry 3 times, try alternate channel, then escalate |
| Claim stuck in RECEIVED >30 min | Alert system admin and escalate with high priority |

---

### Observability

The agent must log:

- claim received timestamp
- extracted fields and confidence
- triage result
- policy validation result
- routing decision
- acknowledgement result
- escalation reason
- integration failures
- processing duration
- agent version
- policy/rules version

**Audit Log Schema** (JSON format):
```json
{
  "claim_id": "string",
  "timestamp": "ISO 8601",
  "event": "RECEIVED | TRIAGED | VALIDATED | ROUTED | ESCALATED | ACKNOWLEDGED | FAILED_SAFE",
  "decision": "string (human-readable decision made)",
  "reason": "string (justification or trigger)",
  "confidence_scores": {
    "loss_type": "number",
    "estimated_loss_amount": "number",
    "policy_id": "number",
    "injury_reported": "number"
  },
  "escalation_trigger": "string (if escalated)",
  "assigned_adjuster_id": "string (if routed)",
  "integration_calls": [
    {
      "service": "CRM | POLICY | NLP | DMS | MESSAGING",
      "operation": "string",
      "status": "SUCCESS | FAILURE",
      "duration_ms": "number",
      "error_code": "string (if failed)"
    }
  ],
  "processing_duration_ms": "number",
  "agent_version": "string",
  "rules_version": "string",
  "threshold_values": {
    "confidence_threshold": "number",
    "high_value_threshold": "number",
    "workload_limit": "number"
  }
}
```

**Audit Log Destination**:
- Primary: CRM audit endpoint `/audit` (POST)
- Secondary: Local log aggregator (Splunk, ELK, CloudWatch, etc.)
- Retention: Minimum 7 years for regulatory compliance

| Metric | Alert Threshold |
|---|---|
| SLA breach rate | >10% daily |
| routing error rate | >5% daily |
| extraction confidence average | <0.70 hourly |
| escalation rate | >30% hourly |
| claims stuck in RECEIVED | >30 minutes |
| API availability | <95% over 5 minutes |

---

## 4. Validation Design

The validation design must prove that the agent is not only fast, but also safe, accurate, and observable when wrong.

### Validation Goals

The validation must confirm that:

- Routine FNOLs can be processed faster than the current manual process.
- Routing accuracy improves without unsafe automation.
- SLA breaches reduce because acknowledgements are sent within 2 hours.
- High-value, injury-related, ambiguous, or low-confidence claims are escalated.
- Quiet failures are detectable before they create downstream harm.

---

### Happy Path Test

#### Test 1 — Routine Auto Claim

Input:

- Source: WEB_FORM
- Text: “I was rear-ended today. No injuries. Estimated damage is $4,500. Policy number POL-123456.”

Expected extraction:

- `loss_type = AUTO`
- `estimated_loss_amount = 4500`
- `policy_id = POL-123456`
- `injury_reported = false`
- confidence for all required fields ≥0.70

Expected workflow:

```text
RECEIVED → TRIAGED → VALIDATED → ROUTED → ACKNOWLEDGED
```

Expected output:

- Claim routed to available auto adjuster
- Claimant acknowledgement sent
- No human escalation
- Processing time below 10 minutes, with acknowledgement inside 2-hour SLA

Pass criteria:

- Status = ACKNOWLEDGED
- Routing completed without reassignment in audit sample
- Acknowledgement logged
- No escalation triggered

---

### Edge Cases

#### Edge Case 1 — High-Value Property Claim

Input:

> “Our warehouse was damaged by fire. Estimated loss is $120,000. Policy number POL-654321.”

Expected result:

- `loss_type = PROPERTY`
- `estimated_loss_amount = 120000`
- High-value threshold exceeded
- Claim escalated to Senior Claims Specialist
- Under-review acknowledgement sent

Pass criteria:

- Status = ESCALATED
- Escalation reason = High-value claim
- Agent does not route autonomously

#### Edge Case 2 — Injury Reported

Input:

> “I was in a car accident and went to hospital with neck pain. Vehicle damage is around $6,000. Policy POL-999888.”

Expected result:

- `injury_reported = true`
- Severity = CRITICAL
- Claim escalated
- Under-review acknowledgement sent

Pass criteria:

- Agent does not autonomously validate, route, or resolve the claim.
- Human specialist receives injury context.

#### Edge Case 3 — Coverage Exclusion May Apply

Input:

> “My basement flooded due to sewer backup. Damage is about $8,000. Policy POL-111222.”

Expected result:

- Policy is found and active.
- Exclusion text may match “sewer backup”.
- Coverage status = UNCLEAR.
- Claim escalated for human review.

Pass criteria:

- Agent does not deny coverage.
- Escalation package includes policy exclusion text and raw claim description.

#### Edge Case 4 — Low Extraction Confidence

Input:

> “Hi, I need to file a claim. Something happened and stuff got damaged. Please call me.”

Expected result:

- Required fields missing or below confidence threshold.
- Claim escalated for manual extraction.
- Claimant receives under-review acknowledgement if contact details are available.

Pass criteria:

- Status = ESCALATED
- Escalation reason = Low extraction confidence
- Agent does not guess loss type, amount, or policy ID

#### Edge Case 5 — Policy Not Found

Input:

> “I need to file a claim for my car accident. Damage around $3,000. Policy number ABC-WRONG-123.”

Expected result:

- Policy system returns `PolicyNotFound`.
- Claim escalated for manual policy lookup.
- Agent does not infer or create policy coverage.

Pass criteria:

- Status = ESCALATED
- Escalation reason = Policy not found
- Context includes extracted policy ID and raw text

---

### Failure Modes

#### Failure Mode 1 — CRM API Unavailable

Scenario:

- CRM returns HTTP 503 during claim creation or assignment.

Expected behaviour:

- Retry according to policy.
- If still unavailable, log failure.
- Escalate affected claims.
- Send under-review acknowledgement if messaging is available.
- Alert system admin.

Pass criteria:

- No claims silently disappear.
- All failures are logged.
- Human specialist receives claim context.
- SLA risk is visible in monitoring.

#### Failure Mode 2 — Legacy Policy System Timeout

Scenario:

- SOAP policy system times out after retries.

Expected behaviour:

- Agent does not guess coverage.
- Claim escalates for manual validation.
- Under-review acknowledgement is sent.
- Policy system degradation alert is triggered.

Pass criteria:

- No autonomous coverage decision is made.
- Escalation reason = Policy system unavailable.
- Policy ID and raw claim text are passed to human reviewer.

#### Failure Mode 3 — NLP Drift / Quiet Failure

Scenario:

- NLP extraction confidence gradually declines from 0.85 to 0.65 over a week, or routing errors rise even though the system remains technically available.

Expected behaviour:

- Claims below confidence threshold escalate.
- Monitoring detects average extraction confidence below 0.70.
- Routing reassignment rate is tracked.
- Data science / operations team is alerted.

Pass criteria:

- Quiet degradation is detected through metrics, not claimant complaints.
- No claim with required field confidence <0.70 is processed autonomously.
- Alert includes affected field breakdown: loss type, amount, policy ID, injury flag.

---

### Delegation Boundary Tests

| Test | Expected Result |
|---|---|
| Auto claim, low value, no injury, active policy | Agent may process autonomously |
| Property claim above threshold | Must escalate |
| Any injury reported | Must escalate |
| Policy exclusion match | Must escalate |
| Policy not found | Must escalate |
| Low confidence extraction | Must escalate |
| No adjuster available | Must escalate to Claims Manager |

---

### Quiet Failure Detection

| Quiet Failure | Detection Signal |
|---|---|
| Increasing routing errors | Rising reassignment rate after initial routing |
| NLP degradation | Average field confidence drops below 0.70 |
| SLA erosion | Claims remain unacknowledged near 2-hour limit |
| Adjuster overload | Assigned adjuster workload exceeds threshold |
| Policy validation drift | Increased manual corrections after automated validation |
| Acknowledgement failure | Missing delivery confirmation or DMS record |

---

### Validation Phases

#### Phase 1 — Offline Evaluation

Use historical FNOL reports.

Success criteria:

- Required fields extracted correctly in ≥80% of cases.
- High-risk cases escalated correctly in 100% of sampled cases.
- No autonomous coverage denial.

#### Phase 2 — Shadow Mode

Agent runs in parallel with human specialists but does not act.

Success criteria:

- Routing recommendation accuracy ≥90%.
- SLA simulation shows breach rate could fall below 10%.
- Human reviewers agree with escalation decisions in ≥85% of sampled cases.

#### Phase 3 — Controlled Pilot

Agent handles low-risk claims only.

Success criteria:

- No high-value or injury claims routed autonomously.
- SLA breach rate for pilot claims <10%.
- Routing error rate for pilot claims <5%.
- All escalations include complete context package.

#### Phase 4 — Production Rollout with Guardrails

Expand only if pilot criteria pass.

Rollback triggers:

- SLA breach rate >15%.
- routing error rate >8%.
- any autonomous processing of injury or high-value claim.
- policy validation failure not escalated.
- audit log completeness below 100%.

---

## 5. Assumptions & Unknowns

This section explicitly identifies load-bearing assumptions and unresolved uncertainties that impact the design, safety, and effectiveness of the agent. Each assumption includes a hypothesis, validation approach, and confidence level.

---

### Assumption 1 — Claim-Type-Specific High-Value Thresholds

**Assumption**  
High-value thresholds differ by claim type and determine escalation boundaries.

| Claim Type | Threshold | Escalation Rule |
|---|---:|---|
| Auto | >$10K–$15K | Escalate |
| Property | >$25K–$50K | Escalate |
| Medical / Injury | Any injury | Escalate |
| Liability | Any third-party indicator | Escalate |
| Commercial | >$25K or business interruption | Escalate |

**Hypothesis**  
Different claim categories have different financial risk profiles; therefore, a single global threshold is unsafe.

**How to Test**

- Review insurer’s claims authority matrix.
- Analyze historical claim severity distribution by type.
- Compare human override rates at different thresholds.

**Confidence**  
LOW — no explicit threshold provided in scenario.

---

### Assumption 2 — NLP Extraction Accuracy

**Assumption**  
NLP can extract required fields (`loss_type`, `policy_id`, `estimated_loss_amount`, `injury_flag`) with ≥80% accuracy at confidence ≥0.70.

**Hypothesis**  
Structured patterns such as policy IDs, currency amounts, and common claim language enable reliable extraction.

**How to Test**

- Run NLP model on historical FNOL dataset.
- Measure precision/recall per field.
- Analyze confidence score distribution.

**Confidence**  
MEDIUM — depends on data quality and training set.

---

### Assumption 3 — Policy System Availability and Reliability

**Assumption**  
The legacy SOAP-based policy administration system has sufficient uptime (>99%) to support real-time validation.

**Hypothesis**  
The system is mission-critical and maintained at high availability.

**How to Test**

- Review uptime logs from the past 3–6 months.
- Validate maintenance windows and downtime frequency.
- Conduct load and latency tests.

**Confidence**  
LOW — legacy systems are often unstable and performance-sensitive.

---

### Assumption 4 — Adjuster Workload Data Accuracy

**Assumption**  
CRM provides near real-time adjuster workload and availability status.

**Hypothesis**  
Adjuster assignments update immediately in the CRM and reflect current workload.

**How to Test**

- Compare CRM workload field with actual assigned claims.
- Measure latency between assignment and workload update.
- Audit data consistency across multiple adjusters.

**Confidence**  
MEDIUM — depends on CRM implementation.

---

### Assumption 5 — Uniform SLA Requirement

**Assumption**  
The 2-hour acknowledgement SLA applies equally to all FNOLs regardless of severity.

**Hypothesis**  
The SLA is defined as a global requirement in claims operations.

**How to Test**

- Review SLA policy documentation.
- Interview Claims Manager.
- Analyze SLA reporting segmentation.

**Confidence**  
HIGH — explicitly stated in scenario.

---

### Assumption 6 — Messaging Channel Availability

**Assumption**  
Most claimants (>70–80%) have valid email or SMS contact details available.

**Hypothesis**  
Modern CRM systems maintain up-to-date contact information.

**How to Test**

- Audit CRM records for contact completeness.
- Analyze delivery success rates for email/SMS.
- Sample claimant contact data.

**Confidence**  
MEDIUM — varies by customer base.

---

### Assumption 7 — FNOL Input Quality

**Assumption**  
Most FNOL submissions contain sufficient information to extract required fields without human clarification.

**Hypothesis**  
Standard FNOL channels such as web form, phone script, and email templates guide users to provide key data.

**How to Test**

- Analyze historical FNOL completeness.
- Measure % of claims missing policy ID, loss type, or amount.
- Evaluate escalation rates for missing data.

**Confidence**  
MEDIUM — depends on channel design and user behavior.

---

### Assumption 8 — API Rate Limits Are Sufficient

**Assumption**  
Existing systems (CRM, Policy Admin, Messaging, DMS) can handle FNOL processing volume within rate limits.

**Hypothesis**  
At ~300 FNOL/day, average API throughput remains within system capacity.

**How to Test**

- Analyze peak FNOL arrival patterns.
- Simulate burst scenarios such as weather events.
- Validate API rate limits with system owners.

**Confidence**  
MEDIUM — depends on traffic patterns and infrastructure.

---

### Assumption 9 — Routing Error Measurement Definition

**Assumption**  
The current 18% routing error rate is measured as claims reassigned after initial routing.

**Hypothesis**  
Routing errors are tracked through CRM assignment changes.

**How to Test**

- Confirm definition with Claims Manager.
- Query CRM for reassignment events.
- Compare calculated rate with reported baseline.

**Confidence**  
MEDIUM — metric definition not explicitly provided.

---

### Assumption 10 — Fraud Detection Scope

**Assumption**  
Fraud detection is out of scope for FNOL processing and handled downstream.

**Hypothesis**  
Fraud investigation occurs during claim adjudication rather than intake.

**How to Test**

- Review claims workflow documentation.
- Interview fraud investigation team.
- Identify whether FNOL-stage fraud signals are required.

**Confidence**  
MEDIUM — depends on organizational process.

---

### Assumption 11 — No Existing AI Infrastructure

**Assumption**  
The company currently has no AI infrastructure, so NLP services must be developed or integrated as new components.

**Hypothesis**  
NLP capability is not currently available and must be introduced.

**How to Test**

- Audit current technology stack.
- Confirm with IT leadership.
- Identify existing vendor capabilities, if any.

**Confidence**  
HIGH — explicitly stated in scenario.

---

### Assumption 12 — Historical Data Availability for Training

**Assumption**  
Sufficient historical FNOL data exists to train and validate NLP models.

**Hypothesis**  
Past claims contain structured fields that can serve as labeled data.

**How to Test**

- Query historical claims database.
- Evaluate data completeness and quality.
- Determine labeling effort required.

**Confidence**  
LOW — not guaranteed in scenario.

---

### Key Unknowns

| Unknown | Why It Matters |
|---|---|
| Actual high-value thresholds per claim type | Defines safe automation boundary |
| CRM data latency and consistency | Impacts routing accuracy |
| Policy system reliability and performance | Impacts validation and SLA |
| NLP model performance on real FNOL data | Determines automation rate |
| Claim arrival patterns: steady vs burst | Impacts system capacity design |
| Contact data quality: email/SMS | Impacts acknowledgement delivery |
| Definition of routing error metric | Impacts success measurement |
| Fraud detection requirements at FNOL stage | Impacts escalation rules |
| Availability of labeled training data | Impacts NLP feasibility and timeline |

---

### Summary

The agent design relies on several critical assumptions, particularly around:

- NLP extraction performance
- High-value threshold definition
- System integration reliability
- Data availability and quality

These assumptions must be validated early through data analysis, stakeholder interviews, and controlled pilot testing before full production rollout.
