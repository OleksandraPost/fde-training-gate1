#!/usr/bin/env python3
"""
FNOL Claims Processing Agent
Prototype implementation based on Gate 1 specification
"""

import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum
import random
import time


class ClaimStatus(Enum):
    RECEIVED = "RECEIVED"
    TRIAGED = "TRIAGED"
    VALIDATED = "VALIDATED"
    ROUTED = "ROUTED"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    ESCALATED = "ESCALATED"
    FAILED_SAFE = "FAILED_SAFE"


class LossType(Enum):
    AUTO = "AUTO"
    PROPERTY = "PROPERTY"
    MEDICAL = "MEDICAL"
    LIABILITY = "LIABILITY"
    COMMERCIAL = "COMMERCIAL"
    OTHER = "OTHER"


class Severity(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class PolicyStatus(Enum):
    ACTIVE = "ACTIVE"
    LAPSED = "LAPSED"
    CANCELLED = "CANCELLED"


class Config:
    """Load and manage agent configuration"""

    def __init__(self, config_path: str = "config.json"):
        with open(config_path, 'r') as f:
            self.config = json.load(f)

    def get_confidence_threshold(self) -> float:
        return self.config['thresholds']['confidence']

    def get_high_value_threshold(self, loss_type: str) -> float:
        return self.config['thresholds']['high_value'].get(loss_type, 10000)

    def get_workload_limit(self) -> int:
        return self.config['thresholds']['adjuster_workload_limit']

    def get_indicators(self, indicator_type: str) -> List[str]:
        return self.config['indicators'].get(indicator_type, [])

    def get_agent_version(self) -> str:
        return self.config['agent_version']

    def get_rules_version(self) -> str:
        return self.config['rules_version']


class MockNLPService:
    """Mock NLP extraction service"""

    @staticmethod
    def extract_fields(raw_text: str) -> Dict:
        """
        Simulates NLP extraction with pattern matching
        In production, this would call the actual NLP API
        """
        text_lower = raw_text.lower()

        # Extract loss type
        loss_type = "OTHER"
        loss_type_confidence = 0.5
        if "car" in text_lower or "vehicle" in text_lower or "auto" in text_lower or "collision" in text_lower or "rear" in text_lower:
            loss_type = "AUTO"
            loss_type_confidence = 0.95
        elif "house" in text_lower or "home" in text_lower or "property" in text_lower or "warehouse" in text_lower or "fire" in text_lower:
            loss_type = "PROPERTY"
            loss_type_confidence = 0.90
        elif "injury" in text_lower or "hospital" in text_lower or "medical" in text_lower or "hurt" in text_lower:
            loss_type = "MEDICAL"
            loss_type_confidence = 0.92
        elif "liability" in text_lower or "other driver" in text_lower or "pedestrian" in text_lower:
            loss_type = "LIABILITY"
            loss_type_confidence = 0.88
        elif "business" in text_lower or "commercial" in text_lower:
            loss_type = "COMMERCIAL"
            loss_type_confidence = 0.85

        # Extract estimated amount
        estimated_amount = None
        amount_confidence = 0.0
        amount_pattern = r'\$?([\d,]+)'
        amounts = re.findall(amount_pattern, raw_text)
        if amounts:
            estimated_amount = float(amounts[0].replace(',', ''))
            amount_confidence = 0.90

        # Extract policy ID
        policy_id = None
        policy_confidence = 0.0
        # Look for patterns like "POL-123456" or "policy number POL-123456"
        policy_pattern = r'(?:policy\s+(?:number|num|#)?[\s:]*)([A-Z]{3}-\d{6})'
        policy_match = re.search(policy_pattern, raw_text, re.IGNORECASE)
        if policy_match:
            policy_id = policy_match.group(1).upper()
            policy_confidence = 0.95

        # Detect injury
        injury_keywords = ["injury", "hurt", "hospital", "medical", "pain", "injured", "ambulance"]
        injury_reported = any(keyword in text_lower for keyword in injury_keywords)
        injury_confidence = 0.99 if injury_reported else 0.99

        # Extract date of loss (simplified - assume today if "today" mentioned, otherwise use received date)
        date_of_loss = None
        date_confidence = 0.0
        if "today" in text_lower:
            date_of_loss = datetime.now().strftime("%Y-%m-%d")
            date_confidence = 0.85

        # Extract loss cause
        loss_cause = None
        cause_confidence = 0.0
        causes = {
            "collision": ["collision", "hit", "crash", "rear-end", "rear-ended"],
            "fire": ["fire", "burned", "burning"],
            "flood": ["flood", "flooded", "water damage"],
            "sewer backup": ["sewer", "backup"],
            "theft": ["stolen", "theft", "burglary"],
            "vandalism": ["vandalism", "vandalized"]
        }
        for cause, keywords in causes.items():
            if any(kw in text_lower for kw in keywords):
                loss_cause = cause
                cause_confidence = 0.88
                break

        return {
            "loss_type": {"value": loss_type, "confidence": loss_type_confidence},
            "estimated_loss_amount": {"value": estimated_amount, "confidence": amount_confidence},
            "policy_id": {"value": policy_id, "confidence": policy_confidence},
            "injury_reported": {"value": injury_reported, "confidence": injury_confidence},
            "date_of_loss": {"value": date_of_loss, "confidence": date_confidence},
            "loss_cause": {"value": loss_cause, "confidence": cause_confidence}
        }


class MockPolicyService:
    """Mock Policy Administration System"""

    # Mock policy database
    POLICIES = {
        "POL-123456": {
            "status": "ACTIVE",
            "coverage_types": ["AUTO"],
            "exclusions": ["racing", "intentional damage"],
            "effective_date": "2025-01-01",
            "expiry_date": "2027-01-01"
        },
        "POL-654321": {
            "status": "ACTIVE",
            "coverage_types": ["PROPERTY"],
            "exclusions": ["flood", "earthquake"],
            "effective_date": "2024-06-01",
            "expiry_date": "2026-06-01"
        },
        "POL-999888": {
            "status": "ACTIVE",
            "coverage_types": ["AUTO"],
            "exclusions": [],
            "effective_date": "2025-03-01",
            "expiry_date": "2027-03-01"
        },
        "POL-111222": {
            "status": "ACTIVE",
            "coverage_types": ["PROPERTY"],
            "exclusions": ["sewer backup", "flood"],
            "effective_date": "2024-01-01",
            "expiry_date": "2026-01-01"
        }
    }

    @staticmethod
    def get_policy_details(policy_id: str, date_of_loss: str) -> Optional[Dict]:
        """Retrieve policy details"""
        return MockPolicyService.POLICIES.get(policy_id)


class MockCRMService:
    """Mock CRM service"""

    # Mock claimants
    CLAIMANTS = {
        "CLM-001": {"name": "John Doe", "email": "john@example.com", "phone": "+1234567890"},
        "CLM-002": {"name": "Jane Smith", "email": "jane@example.com", "phone": "+1234567891"}
    }

    # Mock adjusters
    ADJUSTERS = [
        {"adjuster_id": "ADJ-001", "name": "Alice Johnson", "specialization": ["AUTO"], "workload": 5, "available": True},
        {"adjuster_id": "ADJ-002", "name": "Bob Williams", "specialization": ["PROPERTY"], "workload": 12, "available": True},
        {"adjuster_id": "ADJ-003", "name": "Carol Davis", "specialization": ["AUTO", "LIABILITY"], "workload": 8, "available": True},
        {"adjuster_id": "ADJ-004", "name": "Dave Miller", "specialization": ["MEDICAL"], "workload": 15, "available": True},
        {"adjuster_id": "ADJ-005", "name": "Eve Brown", "specialization": ["COMMERCIAL", "PROPERTY"], "workload": 10, "available": True}
    ]

    @staticmethod
    def get_claimant(claimant_id: str) -> Optional[Dict]:
        return MockCRMService.CLAIMANTS.get(claimant_id)

    @staticmethod
    def get_available_adjusters(specialization: str, workload_limit: int) -> List[Dict]:
        """Get adjusters with matching specialization and below workload limit"""
        return [
            adj for adj in MockCRMService.ADJUSTERS
            if specialization in adj["specialization"]
            and adj["workload"] < workload_limit
            and adj["available"]
        ]


class AuditLog:
    """Audit logging system"""

    def __init__(self):
        self.logs = []

    def log_event(self, claim_id: str, event: str, decision: str, reason: str,
                  confidence_scores: Dict, escalation_trigger: Optional[str] = None,
                  assigned_adjuster_id: Optional[str] = None,
                  processing_duration_ms: Optional[int] = None,
                  threshold_values: Optional[Dict] = None):
        """Log an audit event"""
        log_entry = {
            "claim_id": claim_id,
            "timestamp": datetime.now().isoformat(),
            "event": event,
            "decision": decision,
            "reason": reason,
            "confidence_scores": confidence_scores,
            "escalation_trigger": escalation_trigger,
            "assigned_adjuster_id": assigned_adjuster_id,
            "processing_duration_ms": processing_duration_ms,
            "agent_version": "1.0.0-prototype",
            "rules_version": "1.0.0",
            "threshold_values": threshold_values
        }
        self.logs.append(log_entry)
        return log_entry

    def get_logs(self) -> List[Dict]:
        return self.logs


class ClaimStore:
    """
    In-memory store for all processed claims with full history
    Supports dashboard operational monitoring
    """

    def __init__(self):
        self.claims = {}  # claim_id -> claim data
        self.api_metrics = {
            "NLP": {"calls": [], "errors": 0, "total_latency": 0},
            "CRM": {"calls": [], "errors": 0, "total_latency": 0},
            "POLICY": {"calls": [], "errors": 0, "total_latency": 0},
            "MESSAGING": {"calls": [], "errors": 0, "total_latency": 0}
        }

    def create_claim(self, claim_id: str, source: str, raw_text: str, claimant_id: str):
        """Initialize a new claim record"""
        self.claims[claim_id] = {
            "claim_id": claim_id,
            "source": source,
            "raw_text": raw_text,
            "claimant_id": claimant_id,
            "status": "RECEIVED",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "state_history": [
                {"state": "RECEIVED", "timestamp": datetime.now().isoformat()}
            ],
            "extracted_fields": {},
            "confidence_scores": {},
            "escalation_reason": None,
            "assigned_adjuster": None,
            "processing_time_ms": None,
            "api_calls": []
        }

    def update_claim_state(self, claim_id: str, state: str, **kwargs):
        """Update claim state and history"""
        if claim_id in self.claims:
            self.claims[claim_id]["status"] = state
            self.claims[claim_id]["updated_at"] = datetime.now().isoformat()
            self.claims[claim_id]["state_history"].append({
                "state": state,
                "timestamp": datetime.now().isoformat()
            })

            # Update additional fields
            for key, value in kwargs.items():
                self.claims[claim_id][key] = value

    def record_api_call(self, claim_id: str, service: str, operation: str,
                       success: bool, latency_ms: float, error: Optional[str] = None):
        """Record an API call for monitoring"""
        api_call = {
            "service": service,
            "operation": operation,
            "success": success,
            "latency_ms": latency_ms,
            "error": error,
            "timestamp": datetime.now().isoformat()
        }

        # Add to claim history
        if claim_id in self.claims:
            self.claims[claim_id]["api_calls"].append(api_call)

        # Add to service metrics
        if service in self.api_metrics:
            self.api_metrics[service]["calls"].append(api_call)
            if not success:
                self.api_metrics[service]["errors"] += 1
            self.api_metrics[service]["total_latency"] += latency_ms

    def get_claim(self, claim_id: str) -> Optional[Dict]:
        """Get a specific claim"""
        return self.claims.get(claim_id)

    def get_all_claims(self) -> List[Dict]:
        """Get all claims"""
        return list(self.claims.values())

    def get_claims_by_state(self, state: str) -> List[Dict]:
        """Get all claims in a specific state"""
        return [c for c in self.claims.values() if c["status"] == state]

    def get_state_counts(self) -> Dict[str, int]:
        """Get count of claims by state"""
        counts = {
            "RECEIVED": 0,
            "TRIAGED": 0,
            "VALIDATED": 0,
            "ROUTED": 0,
            "ACKNOWLEDGED": 0,
            "ESCALATED": 0,
            "FAILED_SAFE": 0
        }
        for claim in self.claims.values():
            status = claim["status"]
            if status in counts:
                counts[status] += 1
        return counts

    def get_escalation_breakdown(self, hours: int = 1) -> Dict:
        """Get escalation statistics"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        escalated_claims = [
            c for c in self.claims.values()
            if c["status"] == "ESCALATED" and
            datetime.fromisoformat(c["created_at"]) > cutoff_time
        ]

        # Group by reason
        by_reason = {}
        by_owner = {
            "Claims Specialist": 0,
            "Senior Claims Specialist": 0,
            "Claims Manager": 0
        }

        for claim in escalated_claims:
            reason = claim.get("escalation_reason", "Unknown")
            by_reason[reason] = by_reason.get(reason, 0) + 1

            # Determine owner based on reason
            if "High-value" in reason or "Injury" in reason:
                by_owner["Senior Claims Specialist"] += 1
            elif "No suitable adjuster" in reason:
                by_owner["Claims Manager"] += 1
            else:
                by_owner["Claims Specialist"] += 1

        return {
            "total": len(escalated_claims),
            "by_reason": by_reason,
            "by_owner": by_owner
        }

    def get_sla_metrics(self) -> Dict:
        """Calculate SLA metrics"""
        sla_hours = 2
        now = datetime.now()

        total_claims = 0
        within_sla = 0
        at_risk = 0

        for claim in self.claims.values():
            # Only count non-failed claims
            if claim["status"] == "FAILED_SAFE":
                continue

            total_claims += 1
            created_at = datetime.fromisoformat(claim["created_at"])
            time_elapsed = (now - created_at).total_seconds() / 3600  # hours

            # Check if acknowledged
            if claim["status"] == "ACKNOWLEDGED":
                if time_elapsed <= sla_hours:
                    within_sla += 1
            elif claim["status"] == "ESCALATED":
                # Escalated claims with acknowledgement sent count as within SLA
                within_sla += 1
            else:
                # Still processing
                if time_elapsed > (sla_hours * 0.75):  # 90 minutes
                    at_risk += 1

        compliance_rate = (within_sla / total_claims * 100) if total_claims > 0 else 100

        return {
            "compliance_rate": round(compliance_rate, 1),
            "within_sla": within_sla,
            "at_risk": at_risk,
            "total": total_claims
        }

    def get_processing_time_percentiles(self) -> Dict:
        """Calculate processing time percentiles"""
        processing_times = [
            c["processing_time_ms"]
            for c in self.claims.values()
            if c.get("processing_time_ms") is not None
        ]

        if not processing_times:
            return {"p50": 0, "p95": 0, "count": 0}

        processing_times.sort()
        n = len(processing_times)

        p50_idx = int(n * 0.50)
        p95_idx = int(n * 0.95)

        return {
            "p50": processing_times[p50_idx] if p50_idx < n else 0,
            "p95": processing_times[p95_idx] if p95_idx < n else 0,
            "count": n
        }

    def get_adjuster_workload(self, adjusters: List[Dict]) -> List[Dict]:
        """Calculate current workload for each adjuster"""
        # Count routed claims per adjuster
        workload_counts = {}
        for claim in self.claims.values():
            if claim["status"] == "ROUTED" and claim.get("assigned_adjuster"):
                adj_id = claim["assigned_adjuster"].get("adjuster_id")
                if adj_id:
                    workload_counts[adj_id] = workload_counts.get(adj_id, 0) + 1

        # Update adjuster workload
        result = []
        for adj in adjusters:
            adj_copy = adj.copy()
            adj_copy["current_workload"] = workload_counts.get(adj["adjuster_id"], adj.get("workload", 0))
            result.append(adj_copy)

        return result

    def get_api_health(self, minutes: int = 5) -> Dict:
        """Get API health metrics for the last N minutes"""
        cutoff_time = datetime.now() - timedelta(minutes=minutes)
        health = {}

        for service, metrics in self.api_metrics.items():
            recent_calls = [
                call for call in metrics["calls"]
                if datetime.fromisoformat(call["timestamp"]) > cutoff_time
            ]

            if not recent_calls:
                health[service] = {
                    "availability": 100.0,
                    "avg_latency_ms": 0,
                    "error_count": 0,
                    "total_calls": 0
                }
            else:
                success_count = sum(1 for call in recent_calls if call["success"])
                total_count = len(recent_calls)
                availability = (success_count / total_count * 100) if total_count > 0 else 100

                total_latency = sum(call["latency_ms"] for call in recent_calls)
                avg_latency = total_latency / total_count if total_count > 0 else 0

                error_count = sum(1 for call in recent_calls if not call["success"])

                health[service] = {
                    "availability": round(availability, 1),
                    "avg_latency_ms": round(avg_latency, 1),
                    "error_count": error_count,
                    "total_calls": total_count
                }

        return health

    def get_nlp_confidence_avg(self, hours: int = 1) -> float:
        """Get average NLP extraction confidence for recent claims"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_claims = [
            c for c in self.claims.values()
            if datetime.fromisoformat(c["created_at"]) > cutoff_time
            and c.get("confidence_scores")
        ]

        if not recent_claims:
            return 0.0

        all_confidences = []
        for claim in recent_claims:
            scores = claim.get("confidence_scores", {})
            all_confidences.extend(scores.values())

        if not all_confidences:
            return 0.0

        return round(sum(all_confidences) / len(all_confidences), 2)


class FNOLAgent:
    """Main FNOL Claims Processing Agent"""

    def __init__(self, config_path: str = "config.json"):
        self.config = Config(config_path)
        self.nlp_service = MockNLPService()
        self.policy_service = MockPolicyService()
        self.crm_service = MockCRMService()
        self.audit_log = AuditLog()
        self.claim_store = ClaimStore()
        self.claim_counter = 1000

    def process_fnol(self, source: str, raw_text: str, claimant_id: str) -> Dict:
        """
        Main processing pipeline for FNOL
        Returns claim result with status, decision trace, and escalation info
        """
        start_time = datetime.now()
        claim_id = f"CLM-{self.claim_counter}"
        self.claim_counter += 1

        result = {
            "claim_id": claim_id,
            "status": None,
            "decision_trace": [],
            "escalation_reason": None,
            "assigned_adjuster": None,
            "acknowledgement_sent": False,
            "processing_time_ms": None
        }

        # Decision 1: Intake Validation
        if not raw_text or raw_text.strip() == "":
            result["status"] = ClaimStatus.FAILED_SAFE.value
            result["decision_trace"].append("FAILED: Empty raw text")
            return result

        if not claimant_id:
            result["status"] = ClaimStatus.ESCALATED.value
            result["escalation_reason"] = "Missing claimant ID"
            result["decision_trace"].append("ESCALATED: Missing claimant ID")
            return result

        received_timestamp = datetime.now()
        result["status"] = ClaimStatus.RECEIVED.value
        result["decision_trace"].append(f"RECEIVED at {received_timestamp.isoformat()}")

        # Create claim in store
        self.claim_store.create_claim(claim_id, source, raw_text, claimant_id)

        self.audit_log.log_event(
            claim_id, ClaimStatus.RECEIVED.value,
            "Claim intake successful", "Valid input",
            {}, None, None, None, None
        )

        # Decision 2: Field Extraction
        # Track NLP API call
        nlp_start = time.time()
        extractions = self.nlp_service.extract_fields(raw_text)
        nlp_duration = (time.time() - nlp_start) * 1000  # milliseconds
        self.claim_store.record_api_call(claim_id, "NLP", "extract_fields", True, nlp_duration)
        confidence_threshold = self.config.get_confidence_threshold()

        confidence_scores = {
            field: extractions[field]["confidence"]
            for field in extractions.keys()
        }

        # Store extracted fields and confidence scores
        extracted_values = {
            field: extractions[field]["value"]
            for field in extractions.keys()
        }
        self.claim_store.update_claim_state(
            claim_id, ClaimStatus.RECEIVED.value,
            extracted_fields=extracted_values,
            confidence_scores=confidence_scores
        )

        # Check if required fields meet confidence threshold
        required_fields = ["loss_type", "policy_id", "injury_reported"]
        low_confidence_fields = []

        for field in required_fields:
            if extractions[field]["confidence"] < confidence_threshold:
                low_confidence_fields.append(field)

        # Special handling for estimated_loss_amount - only required if needed for threshold
        if extractions["estimated_loss_amount"]["value"] is not None:
            if extractions["estimated_loss_amount"]["confidence"] < confidence_threshold:
                low_confidence_fields.append("estimated_loss_amount")

        if low_confidence_fields:
            result["status"] = ClaimStatus.ESCALATED.value
            result["escalation_reason"] = f"Low extraction confidence: {', '.join(low_confidence_fields)}"
            result["decision_trace"].append(f"ESCALATED: Low confidence in {low_confidence_fields}")

            self.claim_store.update_claim_state(
                claim_id, ClaimStatus.ESCALATED.value,
                escalation_reason=result["escalation_reason"]
            )

            self.audit_log.log_event(
                claim_id, ClaimStatus.ESCALATED.value,
                "Escalated due to low extraction confidence",
                f"Fields below {confidence_threshold}: {low_confidence_fields}",
                confidence_scores,
                result["escalation_reason"]
            )

            result["acknowledgement_sent"] = self._send_acknowledgement(
                claim_id, claimant_id, None, is_escalated=True
            )
            return result

        # Extract values
        loss_type = extractions["loss_type"]["value"]
        estimated_amount = extractions["estimated_loss_amount"]["value"]
        policy_id = extractions["policy_id"]["value"]
        injury_reported = extractions["injury_reported"]["value"]
        date_of_loss = extractions["date_of_loss"]["value"] or received_timestamp.strftime("%Y-%m-%d")
        loss_cause = extractions["loss_cause"]["value"]

        result["decision_trace"].append(f"EXTRACTED: loss_type={loss_type}, amount={estimated_amount}, policy={policy_id}, injury={injury_reported}")

        # Decision 3: Severity Triage
        severity, escalation_reason = self._triage_severity(
            loss_type, estimated_amount, injury_reported, raw_text
        )

        result["decision_trace"].append(f"TRIAGED: severity={severity}")

        if escalation_reason:
            result["status"] = ClaimStatus.ESCALATED.value
            result["escalation_reason"] = escalation_reason
            result["decision_trace"].append(f"ESCALATED: {escalation_reason}")

            self.claim_store.update_claim_state(
                claim_id, ClaimStatus.ESCALATED.value,
                escalation_reason=escalation_reason
            )

            self.audit_log.log_event(
                claim_id, ClaimStatus.ESCALATED.value,
                "Escalated during triage",
                escalation_reason,
                confidence_scores,
                escalation_reason,
                threshold_values={"high_value_threshold": self.config.get_high_value_threshold(loss_type)}
            )

            result["acknowledgement_sent"] = self._send_acknowledgement(
                claim_id, claimant_id, None, is_escalated=True
            )
            return result

        result["status"] = ClaimStatus.TRIAGED.value
        self.claim_store.update_claim_state(claim_id, ClaimStatus.TRIAGED.value)
        self.audit_log.log_event(
            claim_id, ClaimStatus.TRIAGED.value,
            f"Triage complete: severity={severity}",
            f"No high-risk indicators detected",
            confidence_scores
        )

        # Decision 4: Policy Coverage Validation
        coverage_status, escalation_reason = self._validate_policy(
            policy_id, loss_type, date_of_loss, loss_cause
        )

        result["decision_trace"].append(f"VALIDATED: coverage={coverage_status}")

        if escalation_reason:
            result["status"] = ClaimStatus.ESCALATED.value
            result["escalation_reason"] = escalation_reason
            result["decision_trace"].append(f"ESCALATED: {escalation_reason}")

            self.claim_store.update_claim_state(
                claim_id, ClaimStatus.ESCALATED.value,
                escalation_reason=escalation_reason
            )

            self.audit_log.log_event(
                claim_id, ClaimStatus.ESCALATED.value,
                "Escalated during policy validation",
                escalation_reason,
                confidence_scores,
                escalation_reason
            )

            result["acknowledgement_sent"] = self._send_acknowledgement(
                claim_id, claimant_id, None, is_escalated=True
            )
            return result

        result["status"] = ClaimStatus.VALIDATED.value
        self.claim_store.update_claim_state(claim_id, ClaimStatus.VALIDATED.value)
        self.audit_log.log_event(
            claim_id, ClaimStatus.VALIDATED.value,
            "Policy validation successful",
            "Coverage confirmed, no exclusions apply",
            confidence_scores
        )

        # Decision 5: Adjuster Routing
        adjuster, escalation_reason = self._route_to_adjuster(loss_type)

        if escalation_reason:
            result["status"] = ClaimStatus.ESCALATED.value
            result["escalation_reason"] = escalation_reason
            result["decision_trace"].append(f"ESCALATED: {escalation_reason}")

            self.claim_store.update_claim_state(
                claim_id, ClaimStatus.ESCALATED.value,
                escalation_reason=escalation_reason
            )

            self.audit_log.log_event(
                claim_id, ClaimStatus.ESCALATED.value,
                "Escalated during routing",
                escalation_reason,
                confidence_scores,
                escalation_reason
            )

            result["acknowledgement_sent"] = self._send_acknowledgement(
                claim_id, claimant_id, None, is_escalated=True
            )
            return result

        result["status"] = ClaimStatus.ROUTED.value
        result["assigned_adjuster"] = adjuster
        result["decision_trace"].append(f"ROUTED to {adjuster['name']} ({adjuster['adjuster_id']})")

        self.claim_store.update_claim_state(
            claim_id, ClaimStatus.ROUTED.value,
            assigned_adjuster=adjuster
        )

        self.audit_log.log_event(
            claim_id, ClaimStatus.ROUTED.value,
            f"Routed to adjuster {adjuster['name']}",
            f"Matched specialization {loss_type}, workload: {adjuster['workload']}",
            confidence_scores,
            assigned_adjuster_id=adjuster['adjuster_id']
        )

        # Decision 6: Claimant Acknowledgement
        result["acknowledgement_sent"] = self._send_acknowledgement(
            claim_id, claimant_id, adjuster, is_escalated=False
        )

        if result["acknowledgement_sent"]:
            result["status"] = ClaimStatus.ACKNOWLEDGED.value
            result["decision_trace"].append("ACKNOWLEDGED: Claimant notified")

            end_time = datetime.now()
            processing_time_ms = int((end_time - start_time).total_seconds() * 1000)
            result["processing_time_ms"] = processing_time_ms

            self.claim_store.update_claim_state(
                claim_id, ClaimStatus.ACKNOWLEDGED.value,
                processing_time_ms=processing_time_ms
            )

            self.audit_log.log_event(
                claim_id, ClaimStatus.ACKNOWLEDGED.value,
                "Claim processing complete",
                "Autonomous processing successful",
                confidence_scores,
                assigned_adjuster_id=adjuster['adjuster_id'],
                processing_duration_ms=processing_time_ms
            )
        else:
            result["status"] = ClaimStatus.ESCALATED.value
            result["escalation_reason"] = "Acknowledgement delivery failed"
            result["decision_trace"].append("ESCALATED: Acknowledgement failed")

        return result

    def _triage_severity(self, loss_type: str, estimated_amount: Optional[float],
                         injury_reported: bool, raw_text: str) -> Tuple[str, Optional[str]]:
        """
        Decision 3: Severity Triage
        Returns (severity, escalation_reason)
        """
        # Check injury - immediate critical + escalation
        if injury_reported:
            return Severity.CRITICAL.value, "Injury reported"

        # Check high-value threshold
        if estimated_amount:
            threshold = self.config.get_high_value_threshold(loss_type)
            if estimated_amount > threshold:
                return Severity.HIGH.value, f"High-value claim: ${estimated_amount} exceeds ${threshold} threshold"

        # Check for third-party liability indicator
        if loss_type == "LIABILITY":
            return Severity.HIGH.value, "Third-party liability claim"

        liability_indicators = self.config.get_indicators("third_party_liability")
        if any(indicator in raw_text.lower() for indicator in liability_indicators):
            return Severity.HIGH.value, "Third-party liability indicator detected"

        # Check for business interruption
        if loss_type == "COMMERCIAL":
            return Severity.HIGH.value, "Commercial claim requires specialist review"

        business_indicators = self.config.get_indicators("business_interruption")
        if any(indicator in raw_text.lower() for indicator in business_indicators):
            return Severity.HIGH.value, "Business interruption indicator detected"

        # Determine routine severity
        if estimated_amount and estimated_amount >= 1000:
            return Severity.MEDIUM.value, None
        else:
            return Severity.LOW.value, None

    def _validate_policy(self, policy_id: str, loss_type: str,
                        date_of_loss: str, loss_cause: Optional[str]) -> Tuple[str, Optional[str]]:
        """
        Decision 4: Policy Coverage Validation
        Returns (coverage_status, escalation_reason)
        """
        # Get policy details
        policy = self.policy_service.get_policy_details(policy_id, date_of_loss)

        if not policy:
            return "UNKNOWN", "Policy not found"

        # Check policy status
        if policy["status"] != "ACTIVE":
            return "NOT_COVERED", f"Policy status: {policy['status']}"

        # Check coverage type match
        if loss_type not in policy["coverage_types"]:
            return "UNCLEAR", f"Loss type {loss_type} not clearly covered"

        # Check exclusions
        if loss_cause and policy["exclusions"]:
            for exclusion in policy["exclusions"]:
                if loss_cause.lower() in exclusion.lower() or exclusion.lower() in loss_cause.lower():
                    return "UNCLEAR", f"Possible exclusion match: {exclusion}"

        return "COVERED", None

    def _route_to_adjuster(self, loss_type: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Decision 5: Adjuster Routing
        Returns (adjuster, escalation_reason)
        """
        workload_limit = self.config.get_workload_limit()
        available_adjusters = self.crm_service.get_available_adjusters(loss_type, workload_limit)

        if not available_adjusters:
            return None, "No suitable adjuster available"

        # Select adjuster with lowest workload
        selected = min(available_adjusters, key=lambda a: a["workload"])
        return selected, None

    def _send_acknowledgement(self, claim_id: str, claimant_id: str,
                             adjuster: Optional[Dict], is_escalated: bool) -> bool:
        """
        Decision 6: Send claimant acknowledgement
        Returns True if successful
        """
        claimant = self.crm_service.get_claimant(claimant_id)
        if not claimant:
            return False

        if is_escalated:
            message = f"""Subject: Claim {claim_id} Under Review

Your claim has been received and is currently under review by our specialist team.

Claim Reference: {claim_id}
Date Received: {datetime.now().strftime("%Y-%m-%d %H:%M")}

We will contact you within 2 business days with next steps. Please reference your claim number in any correspondence.

Thank you,
Claims Team"""
        else:
            message = f"""Subject: Claim {claim_id} Received

Your claim has been received and assigned to {adjuster['name']} from our {adjuster['specialization'][0]} team.

Claim Reference: {claim_id}
Date Received: {datetime.now().strftime("%Y-%m-%d %H:%M")}
Assigned Adjuster: {adjuster['name']}

Your adjuster will contact you within 2 business days. If you have urgent questions, please reference your claim number.

Thank you,
Claims Team"""

        # In production, would call messaging service API
        # For prototype, we simulate success
        return True

    def get_audit_logs(self) -> List[Dict]:
        """Retrieve all audit logs"""
        return self.audit_log.get_logs()

    def get_claim_store(self) -> ClaimStore:
        """Retrieve claim store for dashboard"""
        return self.claim_store


if __name__ == "__main__":
    # Example usage
    agent = FNOLAgent("config.json")

    # Test case 1: Routine auto claim
    result1 = agent.process_fnol(
        source="WEB_FORM",
        raw_text="I was rear-ended today. No injuries. Estimated damage is $4,500. Policy number POL-123456.",
        claimant_id="CLM-001"
    )

    print("Test 1 - Routine Auto Claim:")
    print(json.dumps(result1, indent=2))
    print()

    # Test case 2: High-value property claim
    result2 = agent.process_fnol(
        source="EMAIL",
        raw_text="Our warehouse was damaged by fire. Estimated loss is $120,000. Policy number POL-654321.",
        claimant_id="CLM-002"
    )

    print("Test 2 - High-Value Property Claim:")
    print(json.dumps(result2, indent=2))
