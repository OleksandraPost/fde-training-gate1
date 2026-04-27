# FNOL Agent Prototype - Quick Start

## 1. Install Dependencies

```bash
cd prototype
pip install -r requirements.txt
```

## 2. Run the Web Interface

```bash
python3 web_app.py
```

## 3. Open Browser

Navigate to: **http://localhost:5000**

## 4. Test Example Scenarios

Click any of the 6 example cards:

1. **Routine Auto Claim** → Should process autonomously
2. **High-Value Property** → Should escalate
3. **Injury Reported** → Should escalate
4. **Exclusion Match** → Should escalate
5. **Low Confidence** → Should escalate
6. **Policy Not Found** → Should escalate

## 5. View Results

After clicking "Process FNOL", you'll see:
- ✓ Claim status (ACKNOWLEDGED or ESCALATED)
- ✓ Decision trace (step-by-step processing)
- ✓ Adjuster assignment (if routed)
- ✓ Escalation reason (if escalated)
- ✓ Processing time

## Expected Results

| Scenario | Status | Routing |
|---|---|---|
| Routine Auto | ACKNOWLEDGED | Alice Johnson (AUTO) |
| High-Value Property | ESCALATED | None (exceeds $50K) |
| Injury Reported | ESCALATED | None (injury detected) |
| Exclusion Match | ESCALATED | None (sewer backup) |
| Low Confidence | ESCALATED | None (vague text) |
| Policy Not Found | ESCALATED | None (invalid policy) |

## Alternative: Command Line Test

```bash
cd prototype
python3 fnol_agent.py
```

Runs 2 built-in test cases and prints JSON results.

## Demo Preparation

See: `/demo/demo-script.md` for full 20-minute demo walkthrough

## Documentation

- **Usage**: `/prototype/README.md`
- **Builder Handoff**: `/prototype/CLAUDE.md`
- **Build Summary**: `/BUILD_SUMMARY.md`
- **Full Specification**: `/Gate1_Oleksandra_Poshtarenko.md`

## Troubleshooting

**"Module not found: flask"**
→ Run: `pip install -r requirements.txt`

**"Port 5000 already in use"**
→ Edit `web_app.py`, change port to 5001

**"Config file not found"**
→ Make sure you're in `/prototype` directory

## Next Steps

1. Test all 6 scenarios
2. Review decision traces
3. Check `config.json` for thresholds
4. Run demo for stakeholders
5. Review specification buildability report
