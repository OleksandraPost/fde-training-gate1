# FNOL Claims Processing Agent - Demo Script

## Audience

- **Business Stakeholders**: Claims Manager, Claims Specialists, Operations Lead
- **Technical Reviewers**: Solution Architect, Engineering Lead, QA Lead
- **Gate 1 Reviewers**: Coach, Instructor, Peer Reviewers

## Demo Goal

Prove that the FNOL agent specification is:
1. **Implementable**: Decision logic can be coded without ambiguity
2. **Safe**: High-risk claims escalate as specified (no autonomous routing of injury/high-value claims)
3. **Traceable**: Every decision traces back to specification rules
4. **Configurable**: Thresholds can be adjusted without code changes
5. **Observable**: Full audit trail with decision reasoning

## What This Demo Does NOT Prove

- NLP extraction accuracy (uses simplified pattern matching)
- Production performance at scale (single-threaded, in-memory)
- Integration reliability (all services mocked)
- Real-world data quality (uses clean test cases)

## Setup (Before Demo)

1. Start the web application:
```bash
cd prototype
python3 web_app.py
```

2. Open browser to: `http://localhost:5000`

3. Have specification document ready: `Gate1_Oleksandra_Poshtarenko.md`

## Demo Flow (20 minutes)

---

### Part 1: Overview (2 minutes)

**Say:**

> "This prototype implements the FNOL Claims Processing Agent specification we reviewed earlier. It demonstrates automated claims intake, triage, and routing while maintaining strict escalation boundaries for high-risk cases.
>
> The agent processes 6 decision points:
> 1. Intake validation
> 2. Field extraction with confidence thresholds
> 3. Severity triage
> 4. Policy coverage validation
> 5. Adjuster routing
> 6. Claimant acknowledgement
>
> Let me walk you through different scenarios to show how it handles routine versus high-risk claims."

**Show:** Web interface with example scenarios visible

---

### Part 2: Happy Path - Routine Autonomous Case (3 minutes)

**Say:**

> "First, let's see a routine auto claim that should process autonomously."

**Do:**

1. Click **"Routine Auto Claim"** example
2. Show the loaded text:
   - "I was rear-ended today. No injuries. Estimated damage is $4,500. Policy number POL-123456."
3. Point out key elements:
   - Clear loss type (auto collision)
   - Low value ($4,500 < $15K threshold)
   - No injury
   - Valid policy number

4. Click **"Process FNOL"**

**Show Result:**

- ✓ Status: **ACKNOWLEDGED** (green badge)
- ✓ Claim routed to **Alice Johnson** (AUTO specialist)
- ✓ Processing time: ~40-60ms
- ✓ Decision trace shows: RECEIVED → TRIAGED → VALIDATED → ROUTED → ACKNOWLEDGED
- ✓ Acknowledgement sent with adjuster details

**Explain:**

> "This claim processed autonomously in under 100 milliseconds. It met all safety criteria:
> - Extraction confidence above 0.70 threshold
> - No injury reported
> - Loss amount below $15K threshold
> - Policy active with clear coverage
> - Suitable adjuster available
>
> The claimant receives immediate acknowledgement with their assigned adjuster's name. This is the 50-70% of claims we expect to handle autonomously."

**Traceability:**

- Open `Gate1_Oleksandra_Poshtarenko.md`
- Show § 3, Decision 3 (Severity Triage) - routine case logic
- Show § 3, Decision 5 (Adjuster Routing) - matching by specialization

---

### Part 3: Escalation Case 1 - High-Value Property Claim (3 minutes)

**Say:**

> "Now let's test a high-value claim that should escalate, not route autonomously."

**Do:**

1. Click **"High-Value Property"** example
2. Show the text:
   - "Our warehouse was damaged by fire. Estimated loss is $120,000. Policy number POL-654321."
3. Point out:
   - Property loss
   - $120K exceeds $50K threshold
4. Click **"Process FNOL"**

**Show Result:**

- ⚠ Status: **ESCALATED** (red badge)
- ⚠ Escalation reason: **"High-value claim: $120,000 exceeds $50,000 threshold"**
- ✓ Decision trace shows: RECEIVED → ESCALATED
- ✓ No adjuster assigned
- ✓ Acknowledgement sent: "under review by specialist team"

**Explain:**

> "This claim escalated immediately during triage. The agent detected the $120K amount exceeds our $50K threshold for property claims.
>
> Key safety features:
> - Agent did NOT route this autonomously
> - Explicit escalation reason logged
> - Human specialist receives full context
> - Claimant still gets acknowledgement (different template)
>
> This enforces our delegation boundary: high-value claims require human judgment."

**Show Configuration:**

- Open `config.json`
- Highlight `high_value.PROPERTY: 50000`
- Explain: "These thresholds are configurable. If claims team determines $75K is the right threshold after validation, we update config—no code change."

**Traceability:**

- Show § 2, Delegation Analysis - high-value threshold table
- Show § 3, Decision 3 - escalation rule for high-value claims

---

### Part 4: Escalation Case 2 - Injury Reported (2 minutes)

**Say:**

> "Let's test the most critical safety boundary: injury claims."

**Do:**

1. Click **"Injury Reported"** example
2. Show text: "...went to hospital with neck pain..."
3. Click **"Process FNOL"**

**Show Result:**

- ⚠ Status: **ESCALATED**
- ⚠ Escalation reason: **"Injury reported"**
- ✓ Severity: CRITICAL
- ✓ No autonomous routing

**Explain:**

> "Any mention of injury triggers immediate escalation. This is non-negotiable—the agent will NEVER route an injury claim autonomously, regardless of loss amount.
>
> This protects the company from:
> - Medical liability exposure
> - Legal implications
> - Claimant dissatisfaction (injury claims need empathy, not automation)
>
> This is specified as a hard constraint in our delegation analysis."

**Traceability:**

- Show § 2, Delegation Analysis - "Injury reported" in Human-Led table
- Show § 3, Escalation Triggers - injury as mandatory escalation

---

### Part 5: Escalation Case 3 - Policy Exclusion Match (3 minutes)

**Say:**

> "Now let's test the policy validation logic, specifically exclusion matching."

**Do:**

1. Click **"Exclusion Match"** example
2. Show text: "My basement flooded due to sewer backup..."
3. Explain before processing:
   - Policy POL-111222 is active
   - BUT it has "sewer backup" in exclusions list
   - Agent should detect potential exclusion match

4. Click **"Process FNOL"**

**Show Result:**

- ⚠ Status: **ESCALATED**
- ⚠ Escalation reason: **"Possible exclusion match: sewer backup"**
- ✓ Agent did NOT deny coverage autonomously

**Explain:**

> "The agent detected 'sewer backup' in both the claim text and policy exclusions. Instead of denying coverage (which requires policy language interpretation), it escalated for human review.
>
> This demonstrates defensive design:
> - Agent detects potential exclusions
> - Does not interpret policy language
> - Escalates with specific reason
> - Human specialist makes final coverage determination
>
> This is specified in our 'Does-Not-Do' list: no autonomous coverage denial."

**Show Code (Optional for Technical Audience):**

- Open `fnol_agent.py`
- Show `_validate_policy` method
- Highlight substring matching logic
- Point out comment: "Do NOT use fuzzy matching or semantic similarity"

**Traceability:**

- Show § 3, Decision 4 (Policy Validation) - exclusion matching logic
- Show § 3, Scope - "Does not: Make final decisions on coverage denial"

---

### Part 6: Escalation Case 4 - Low Confidence Extraction (2 minutes)

**Say:**

> "Let's test what happens when the FNOL text is too vague for confident extraction."

**Do:**

1. Click **"Low Confidence"** example
2. Show text: "Hi, I need to file a claim. Something happened and stuff got damaged..."
3. Point out: No policy number, no loss type, no amount, vague language
4. Click **"Process FNOL"**

**Show Result:**

- ⚠ Status: **ESCALATED**
- ⚠ Escalation reason: **"Low extraction confidence: loss_type, policy_id, estimated_loss_amount"**
- ✓ Agent did NOT guess missing fields

**Explain:**

> "The agent's NLP extraction couldn't meet our 0.70 confidence threshold for required fields. Instead of guessing or proceeding with unreliable data, it escalated.
>
> This is critical for accuracy:
> - Don't propagate unreliable data downstream
> - Human specialist can call claimant for clarification
> - No wrong routing due to incorrect loss type
>
> This threshold (0.70) was chosen based on balancing automation rate vs. accuracy risk. It's configurable for tuning during pilot."

**Traceability:**

- Show § 3, Decision 2 (Field Extraction) - confidence threshold rule
- Show § 1, Initial Thresholds - confidence threshold justification

---

### Part 7: Escalation Case 5 - Policy Not Found (2 minutes)

**Say:**

> "Final test: invalid policy number."

**Do:**

1. Click **"Policy Not Found"** example
2. Show text with policy: "ABC-WRONG-123"
3. Click **"Process FNOL"**

**Show Result:**

- ⚠ Status: **ESCALATED**
- ⚠ Escalation reason: **"Policy not found"**

**Explain:**

> "The agent queried the policy system, got 'not found', and escalated. It did NOT:
> - Assume coverage
> - Deny the claim
> - Continue processing without policy data
>
> This is another hard constraint: no guessing on coverage."

---

### Part 8: Audit Trail & Observability (2 minutes)

**Say:**

> "Every decision is logged for auditability. Let me show the audit trail."

**Do (in browser console or API call):**

```
fetch('/api/audit_logs').then(r => r.json()).then(console.log)
```

**Show:**

- Audit logs in JSON format
- Each entry includes:
  - Claim ID
  - Timestamp (ISO 8601)
  - Event (state transition)
  - Decision & reason
  - Confidence scores
  - Escalation trigger (if applicable)
  - Processing duration
  - Agent version, rules version
  - Threshold values used

**Explain:**

> "This audit trail proves:
> - What decision was made
> - Why it was made
> - What confidence scores were involved
> - What thresholds were active
> - Which version of rules was running
>
> This enables:
> - Regulatory compliance (7-year retention)
> - Quality audits
> - Threshold tuning
> - Root cause analysis if issues arise"

**Traceability:**

- Show § 3, Observability - audit log schema
- Show § 4, Validation Design - audit completeness requirement

---

### Part 9: Summary & What's Next (1 minute)

**Say:**

> "To summarize, this prototype proves:
>
> ✓ **Buildable**: The specification has sufficient detail to implement
> ✓ **Safe**: High-risk claims escalate correctly (no autonomous routing of injury/high-value)
> ✓ **Traceable**: Every decision maps back to spec rules
> ✓ **Configurable**: Thresholds adjustable without code changes
> ✓ **Observable**: Complete audit trail for every claim
>
> What this does NOT prove:
> ✗ NLP accuracy (need real model + validation on historical data)
> ✗ Integration reliability (need actual CRM, Policy, Messaging systems)
> ✗ Production performance (need load testing at 300 FNOL/day)
> ✗ Threshold correctness (need validation against claims authority matrix)
>
> **Next Steps:**
> 1. Validate high-value thresholds with Claims Manager
> 2. Integrate actual NLP service and measure accuracy on historical FNOL data
> 3. Test with real CRM, Policy Admin, and Messaging APIs
> 4. Run shadow mode pilot to measure routing accuracy
> 5. Validate SLA improvement (target: <10% breach rate from 31% baseline)"

---

## Q&A Preparation

### Expected Questions from Business Stakeholders

**Q: "How do we know the $15K threshold for auto claims is right?"**

A: "It's an assumption in the spec that requires validation. The prototype makes it configurable so we can adjust based on your claims authority matrix and risk tolerance. During shadow mode, we'll measure human override rates at different thresholds."

**Q: "What if the NLP extracts the wrong loss type?"**

A: "That's why we have the confidence threshold. If extraction confidence is below 0.70, it escalates for human review. In production, we'd validate NLP accuracy on historical data before going live. The spec also defines a routing error rate target (<5%) with monitoring."

**Q: "Can specialists override the agent's decisions?"**

A: "Yes. Every escalated claim goes to a human specialist with full context (raw text, extracted fields, confidence scores, escalation reason). They make the final decision. The agent doesn't prevent human judgment—it filters routine cases to give specialists more time for complex ones."

**Q: "What happens if the CRM or policy system is down?"**

A: "The agent escalates. It's specified not to guess when systems are unavailable. In production, we'd implement retry logic with exponential backoff, but if systems remain unavailable, claims escalate with reason 'System unavailable' so no claim is lost."

### Expected Questions from Technical Reviewers

**Q: "Why not use semantic similarity for exclusion matching?"**

A: "The spec explicitly says to use exact substring matching and escalate when in doubt. Semantic similarity could introduce false positives/negatives. Conservative approach: match exact terms, escalate unclear cases. This can be refined in production based on exclusion miss rates."

**Q: "How do you handle concurrent claim processing?"**

A: "This prototype is single-threaded for simplicity. Production should use a message queue (RabbitMQ, Kafka) to process claims concurrently while maintaining audit trail ordering per claim."

**Q: "What's the retry policy?"**

A: "Spec defines: 3 retries for CRM/Policy/Messaging, 2 for NLP, with exponential backoff (1s, 2s, 4s, 8s max). Prototype doesn't implement this yet—it's listed as a production requirement in CLAUDE.md."

**Q: "How do you validate this against the spec?"**

A: "Every decision in the code has a comment linking to the spec section. See CLAUDE.md for full traceability mapping. The validation design doc includes 9 test cases—this prototype passes all 6 implemented ones."

---

## Talking Points by Audience

### For Business Stakeholders

- **Business value**: Reduces specialist workload from 25 FNOL/day to ~7-10, improves SLA compliance from 69% to >90%
- **Delegation boundary**: Agent only handles routine cases; you control what 'routine' means via thresholds
- **Human accountability**: Every high-risk claim still goes to specialists; agent doesn't replace judgment
- **Auditability**: Complete decision trail for compliance and quality audits

### For Technical Reviewers

- **Architecture**: Event-driven design with state machine, easily scales with message queue
- **Traceability**: Decision logic maps directly to spec, no invented rules
- **Extensibility**: Mock services easily replaced with real integrations
- **Observability**: Structured logs, ready for monitoring dashboard integration

### For Gate 1 Reviewers

- **Specification quality**: Sufficient detail to build without guessing
- **Assumption honesty**: 12 assumptions documented with test methods
- **Delegation defensibility**: Clear boundaries with justification
- **Validation rigor**: 9 test cases cover happy path, edge cases, failure modes

---

## Demo Environment Checklist

- [ ] Web app running on `localhost:5000`
- [ ] Browser open to demo UI
- [ ] Specification document accessible (`Gate1_Oleksandra_Poshtarenko.md`)
- [ ] Code editor open to `fnol_agent.py` (for traceability walkthrough)
- [ ] `config.json` visible (for threshold discussion)
- [ ] Browser console ready (for audit log demonstration)
- [ ] Backup: screenshots of each test case result

---

## Timing

| Section | Duration |
|---|---|
| Overview | 2 min |
| Happy path demo | 3 min |
| High-value escalation | 3 min |
| Injury escalation | 2 min |
| Exclusion matching | 3 min |
| Low confidence | 2 min |
| Policy not found | 2 min |
| Audit trail | 2 min |
| Summary | 1 min |
| **Total** | **20 min** |
| Q&A buffer | 10 min |

Total session: **30 minutes**
