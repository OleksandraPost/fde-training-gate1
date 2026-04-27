# FNOL Operations Dashboard - User Guide

## Overview

The Operations Dashboard provides real-time monitoring and operational intelligence for the FNOL Claims Processing Agent. It enables immediate visibility into claim lifecycle, failure detection, and capacity planning.

## Accessing the Dashboard

**URL**: http://localhost:5000/dashboard

Navigate from the main FNOL submission page using the "Operations Dashboard" link in the navigation bar.

---

## Dashboard Sections

### 1. FNOL Pipeline Overview

**Purpose**: Visualize where claims are in the processing lifecycle

**Displays**:
- Real-time count of claims in each state:
  - RECEIVED
  - TRIAGED
  - VALIDATED
  - ROUTED
  - ACKNOWLEDGED
  - ESCALATED

**What to Look For**:
- ⚠ **Bottlenecks**: If RECEIVED count is significantly higher than TRIAGED, extraction may be slow
- ⚠ **Stuck Claims**: If counts remain static over multiple refreshes, investigate

**Use Case**: Identify processing bottlenecks and stuck claims before they breach SLA

---

### 2. SLA Compliance

**Purpose**: Monitor acknowledgement timeliness

**Displays**:
- SLA Compliance Rate (target: >90%)
- Count of claims within SLA
- Count of claims at risk (>90 minutes since received)
- Total claims processed

**Color Coding**:
- 🟢 Green: ≥90% compliance
- 🟡 Yellow: 80-89% compliance
- 🔴 Red: <80% compliance

**What to Look For**:
- ⚠ **At Risk Claims**: Any claims approaching 2-hour limit
- ⚠ **Compliance Drop**: Sudden drop below 90%

**Use Case**: Proactive SLA breach prevention

---

### 3. Processing Time

**Purpose**: Track agent performance

**Displays**:
- P50 (Median): Typical processing time
- P95: 95th percentile (worst-case for most claims)
- Sample size: Number of completed claims

**Targets**:
- P50: <50ms (routine claims)
- P95: <200ms

**What to Look For**:
- ⚠ **P95 Spike**: May indicate system degradation
- ⚠ **Growing Gap**: P95 >> P50 suggests inconsistent performance

**Use Case**: Performance tuning and capacity planning

---

### 4. Escalation Breakdown

**Purpose**: Understand why claims escalate and who handles them

**Displays**:
- Total escalations (last hour)
- Breakdown by reason:
  - Low extraction confidence
  - High-value threshold exceeded
  - Injury reported
  - Policy not found
  - Coverage unclear
  - System failure
- Breakdown by owner:
  - Claims Specialist
  - Senior Claims Specialist
  - Claims Manager

**What to Look For**:
- ⚠ **High Escalation Rate**: >30% of total claims
- ⚠ **System Failure Spikes**: Indicates integration issues
- ⚠ **Low Confidence Trend**: May indicate NLP degradation

**Use Case**: Identify failure patterns, adjust thresholds, workload balancing

---

### 5. Adjuster Workload & Availability

**Purpose**: Monitor routing capacity and load balancing

**Displays**:
- Per-adjuster workload (current / limit)
- Specialization areas
- Availability status
- Visual progress bar showing capacity

**Color Coding**:
- 🟢 Green: <15 claims (normal)
- 🟡 Yellow: 15-19 claims (high)
- 🔴 Red: ≥20 claims (at capacity)

**What to Look For**:
- ⚠ **Adjusters at Capacity**: May cause routing escalations
- ⚠ **Unbalanced Load**: Some adjusters overloaded, others idle
- ⚠ **No Available Adjusters**: For a specialization type

**Use Case**: Workload balancing, capacity planning, routing optimization

---

### 6. System Health

**Purpose**: Monitor integration health and detect failures

**Displays**:
- Per-service metrics (last 5 minutes):
  - CRM API
  - Policy Admin API
  - NLP Extraction Service
  - Messaging Service
- For each service:
  - Availability % (success rate)
  - Average latency (ms)
  - Error count
  - Total calls
- NLP average confidence (last hour)

**Health Indicators**:
- 🟢 Green Dot: ≥99% availability (healthy)
- 🟡 Yellow Dot: 95-98% availability (warning)
- 🔴 Red Dot: <95% availability (critical)

**What to Look For**:
- ⚠ **Availability Drop**: Below 95%
- ⚠ **Latency Spike**: >5 seconds avg latency
- ⚠ **Error Count**: >0 errors in 5-minute window
- ⚠ **NLP Confidence Drop**: <0.70 average

**Use Case**: Early detection of integration failures, performance degradation, model drift

---

## Alert Banner

**Purpose**: Highlight critical operational conditions requiring immediate attention

**Triggers**:
- SLA breach risk (any claims at risk)
- High escalation rate (>30%)
- NLP confidence below threshold (<0.70)
- API availability degraded (<95%)

**Action**: When alert appears, investigate underlying cause immediately

---

## Claim Drill-Down (Interactive)

**Purpose**: Investigate individual claim processing details

**How to Use**:
1. Click any claim ID in tables or pipeline view (future feature)
2. Modal opens with full claim details

**Displays**:
- Basic information (status, created time, source)
- Escalation reason (if applicable)
- Assigned adjuster (if routed)
- Processing time
- Extracted fields with confidence scores
- State history (timestamp for each transition)
- API call history (service, operation, success/failure, latency)
- Raw FNOL text

**Use Case**: Root cause analysis, audit compliance, quality assurance

---

## Auto-Refresh

**Frequency**: Every 10 seconds

**Last Update**: Displayed at top of dashboard

**Use Case**: Real-time monitoring without manual refresh

---

## Operational Decision Support

### Scenario 1: SLA Breach Risk

**What You See**: "At Risk" count > 0

**Action**:
1. Identify which claims are stuck (check Pipeline Overview for bottlenecks)
2. If RECEIVED >> TRIAGED: NLP service may be slow
3. If VALIDATED >> ROUTED: No available adjusters (check Adjuster Workload)
4. Manually intervene on at-risk claims

---

### Scenario 2: High Escalation Rate

**What You See**: Escalation rate >30%

**Action**:
1. Check Escalation Breakdown for dominant reason
2. If "Low extraction confidence": NLP model degraded (check NLP confidence avg)
3. If "High-value": Consider adjusting thresholds in `config.json`
4. If "System failure": Check System Health for failed services

---

### Scenario 3: API Degradation

**What You See**: Red health indicator, errors >0

**Action**:
1. Check which service is failing
2. Verify service owner for incident response
3. Check API call history in individual claims for error details
4. Expect increased escalations until service recovers

---

### Scenario 4: NLP Confidence Drop

**What You See**: NLP avg confidence <0.70

**Action**:
1. Review recent claims with low confidence (Escalation Breakdown)
2. Check if specific field types are problematic (drill into claims)
3. May indicate model drift or data quality issue
4. Alert data science team for model retraining

---

### Scenario 5: Adjuster Overload

**What You See**: Multiple adjusters at capacity (≥20 claims)

**Action**:
1. Consider temporarily increasing workload limit in `config.json`
2. Review if claims are being routed evenly
3. Plan for additional adjuster capacity
4. Check if escalations are due to "No suitable adjuster"

---

## Key Metrics at a Glance

| Metric | Target | Warning | Critical |
|---|---:|---:|---:|
| SLA Compliance | ≥90% | <90% | <80% |
| Escalation Rate | 10-20% | >25% | >30% |
| Processing Time P95 | <200ms | >500ms | >1000ms |
| NLP Confidence Avg | ≥0.80 | <0.80 | <0.70 |
| API Availability | ≥99% | <99% | <95% |
| Adjusters at Capacity | 0 | 1-2 | ≥3 |

---

## Dashboard Best Practices

1. **Monitor Continuously**: Keep dashboard open during business hours
2. **Set Baselines**: Understand normal patterns (time of day, day of week)
3. **Investigate Alerts**: Don't ignore alert banner
4. **Drill Down**: Use claim details to understand root causes
5. **Document Patterns**: Note recurring issues for threshold tuning
6. **Capacity Plan**: Use workload data to forecast adjuster needs
7. **Threshold Tuning**: Use escalation data to refine high-value thresholds

---

## Troubleshooting

### Dashboard Not Loading

**Symptom**: "Loading dashboard data..." never completes

**Fix**:
1. Check web server is running: `python3 web_app.py`
2. Verify API endpoint: http://localhost:5000/api/dashboard_stats
3. Check browser console for errors

---

### Stale Data

**Symptom**: Counts not updating, timestamp frozen

**Fix**:
1. Refresh browser (Ctrl+F5)
2. Check if auto-refresh is paused (see browser console)
3. Restart web server

---

### No Claims Showing

**Symptom**: All state counts show 0

**Reason**: No claims have been processed yet

**Fix**: Submit FNOL through main form first

---

## Integration with Specification

This dashboard implements monitoring requirements from:
- `outputs/success-metrics.md` § Operational Monitoring Metrics
- `outputs/agent-specification.md` § Observability
- `outputs/validation-design.md` § Quiet Failure Detection

All metrics trace back to specification requirements.

---

## Technical Details

### Data Source
- Real-time: Claims processed via `/api/process_fnol`
- Storage: In-memory ClaimStore (not persistent)
- Refresh: Auto-fetch from `/api/dashboard_stats` every 10s

### Metrics Calculation
- State Counts: Current state of all claims
- Escalation Breakdown: Last 1 hour
- SLA Metrics: All claims since server start
- Processing Times: Completed claims only
- API Health: Last 5 minutes
- NLP Confidence: Last 1 hour

### Performance
- Dashboard load: <100ms
- Auto-refresh: Non-blocking (doesn't freeze UI)
- Claim drill-down: <50ms

---

## Future Enhancements

Potential additions:
- Time-series charts (escalation trends, SLA over time)
- Export to CSV/PDF
- Custom time window filters
- Alert webhooks (Slack, PagerDuty)
- Historical comparison
- Predictive SLA breach warnings
- Integration health history

---

## Support

For questions or issues:
- Dashboard not updating: Check browser console
- Metrics seem incorrect: Verify claims were processed via web interface
- Performance issues: Check system resources

---

**Last Updated**: 2026-04-27
**Version**: 1.0.0-prototype
