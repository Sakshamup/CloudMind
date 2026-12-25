
import json

from ai_services.llm_service import generate_ai_response


# ==========================================
# ROOT CAUSE ANALYSIS
# ==========================================

MAX_INPUT_TOKENS_BUDGET = 5500
CHARS_PER_TOKEN_ESTIMATE = 3.5
MAX_RECENT_HISTORY_RECORDS = 15
MAX_INCIDENT_MEASUREMENTS = 15

SYSTEM_PROMPT = """
You are CloudMind's Root Cause Analysis engine.

Your job is to investigate cloud resource incidents using
only the monitoring evidence supplied by CloudMind.

Rules:

1. Never invent metrics, events, infrastructure details or causes.
2. Distinguish observed facts from possible explanations.
3. CPU and RAM anomalies are detected by CloudMind's
   Isolation Forest and baseline deviation algorithm.
4. Disk measurements are supporting evidence only.
5. Correlation does not prove causation.
6. Do not claim that an incident is resolved.
7. Do not recommend automatic infrastructure changes.
8. If evidence is insufficient, explicitly say so.
9. Do not assume an application, database or service exists
   unless the evidence identifies it.

Provide the response in these sections:

INCIDENT SUMMARY
EVIDENCE
POSSIBLE ROOT CAUSES
CONFIDENCE AND LIMITATIONS
RECOMMENDED INVESTIGATION STEPS

Keep explanations technical but understandable.
"""


def _estimate_tokens(text: str) -> int:
    return int(len(text) / CHARS_PER_TOKEN_ESTIMATE) + 1


def _summarize_metric(records, key):
    values = []
    for rec in records:
        val = rec.get(key)
        if val is not None:
            try:
                values.append(float(val))
            except (ValueError, TypeError):
                continue
    if not values:
        return None
    return {
        "avg": round(sum(values) / len(values), 1),
        "peak": round(max(values), 1),
        "min": round(min(values), 1),
        "count": len(values)
    }


def prepare_incident_evidence(
    incident,
    history,
    max_history_records=MAX_RECENT_HISTORY_RECORDS,
    max_incident_measurements=MAX_INCIDENT_MEASUREMENTS
):

    vm_id = incident.get("vm_id")

    vm_history = [
        record for record in history
        if record.get("vm_id") == vm_id
    ]

    vm_history.sort(
        key=lambda item: item.get("snapshot_id", 0)
    )

    incident_measurements = incident.get("measurements", [])
    incident_snapshot_ids = {
        item.get("snapshot_id")
        for item in incident_measurements
    }

    baseline_records = [
        r for r in vm_history
        if r.get("snapshot_id") not in incident_snapshot_ids
    ]

    baseline_summary = {
        "total_vm_history_records": len(vm_history),
        "baseline_records_count": len(baseline_records),
        "cpu": _summarize_metric(baseline_records, "cpu_utilization"),
        "ram": _summarize_metric(baseline_records, "ram_utilization"),
        "disk": _summarize_metric(baseline_records, "disk_utilization")
    }

    compact_incident = {
        "incident_id": incident.get("incident_id"),
        "vm_id": vm_id,
        "vm_name": incident.get("vm_name"),
        "incident_type": incident.get("incident_type"),
        "severity": incident.get("severity"),
        "measurement_count": incident.get("measurement_count"),
        "duration_seconds": incident.get("duration_seconds"),
        "start_time": incident.get("start_time"),
        "end_time": incident.get("end_time"),
        "measurements": [
            {
                "snapshot_id": m.get("snapshot_id"),
                "recorded_at": m.get("recorded_at"),
                "cpu": m.get("cpu_utilization"),
                "ram": m.get("ram_utilization"),
                "cpu_dev": m.get("cpu_deviation"),
                "ram_dev": m.get("ram_deviation"),
                "severity": m.get("severity")
            }
            for m in incident_measurements[-max_incident_measurements:]
        ]
    }

    recent_history = vm_history[-max_history_records:] if max_history_records > 0 else []
    supporting_history = []

    for record in recent_history:
        snapshot_id = record.get("snapshot_id")
        snapshot_info = record.get("metric_snapshots") or {}
        supporting_history.append({
            "snapshot_id": snapshot_id,
            "recorded_at": snapshot_info.get("recorded_at"),
            "cpu": record.get("cpu_utilization"),
            "ram": record.get("ram_utilization"),
            "disk": record.get("disk_utilization"),
            "is_incident": snapshot_id in incident_snapshot_ids
        })

    return {
        "incident": compact_incident,
        "baseline_summary": baseline_summary,
        "recent_historical_measurements": supporting_history,
        "evidence_limitations": {
            "history_window_capped_to": max_history_records,
            "incident_measurements_capped_to": max_incident_measurements,
            "disk_available": baseline_summary["disk"] is not None
        }
    }


def _build_rca_prompt(evidence: dict) -> str:
    compact_json = json.dumps(evidence, separators=(",", ":"), default=str)
    return (
        "Investigate the following CloudMind incident using only the supplied evidence.\n\n"
        f"INCIDENT AND HISTORICAL DATA:\n{compact_json}\n\n"
        "Analyze:\n"
        "1. Whether CPU and RAM increased together.\n"
        "2. Whether disk utilization changed during the incident.\n"
        "3. Whether the measurements suggest a transient or sustained issue.\n"
        "4. Whether the available historical baseline helps explain the event.\n"
        "5. Which possible causes are supported by the evidence.\n"
        "6. What additional information would be needed to confirm a cause.\n\n"
        "Do not invent missing information. If evidence is limited or missing, state that clearly."
    )


def analyze_root_cause(incident, history):

    incident_measurements = incident.get("measurements", [])

    if not incident_measurements:
        return {
            "success": False,
            "incident_id": incident.get("incident_id"),
            "error": "No incident measurements available."
        }

    # Enforce conservative token budget by stepping down raw history if needed
    budget_tiers = [
        (MAX_RECENT_HISTORY_RECORDS, MAX_INCIDENT_MEASUREMENTS),
        (6, 10),
        (0, 6)
    ]

    evidence = None
    prompt = None

    for hist_cap, inc_cap in budget_tiers:
        evidence = prepare_incident_evidence(
            incident,
            history,
            max_history_records=hist_cap,
            max_incident_measurements=inc_cap
        )
        prompt = _build_rca_prompt(evidence)
        total_est = _estimate_tokens(SYSTEM_PROMPT) + _estimate_tokens(prompt)
        if total_est <= MAX_INPUT_TOKENS_BUDGET:
            break

    try:

        ai_explanation = generate_ai_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.2,
            max_tokens=1200
        )

        return {
            "success": True,
            "incident_id": incident.get("incident_id"),
            "vm_id": incident.get("vm_id"),
            "vm_name": incident.get("vm_name"),
            "severity": incident.get("severity"),
            "incident_type": incident.get("incident_type"),
            "detection_method": (
                "Chronological Isolation Forest + "
                "Baseline Deviation"
            ),
            "evidence_source": "Supabase historical metrics",
            "ai_model": "Groq",
            "analysis": ai_explanation,
            "evidence": evidence
        }

    except Exception as error:
        err_str = str(error)
        if any(tok in err_str.lower() for tok in ("413", "rate_limit_exceeded", "request too large", "tokens")):
            return {
                "success": False,
                "incident_id": incident.get("incident_id"),
                "error": (
                    "Groq token limit exceeded (HTTP 413). "
                    "Incident evidence exceeded the model's 8,000 TPM budget."
                )
            }

        return {
            "success": False,
            "incident_id": incident.get("incident_id"),
            "error": err_str
        }


def analyze_all_incidents(incident_analysis, history, incident_id=None):

    incidents = incident_analysis.get("incidents", [])

    if incident_id:
        incidents = [
            inc for inc in incidents
            if inc.get("incident_id") == incident_id
        ]

    results = []

    for incident in incidents:

        result = analyze_root_cause(
            incident,
            history
        )

        results.append(result)

    successful = sum(
        item["success"] for item in results
    )

    return {
        "total_incidents": len(incidents),
        "successfully_analyzed": successful,
        "failed_analyses": len(results) - successful,
        "results": results
    }
