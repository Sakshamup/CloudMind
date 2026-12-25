
import json

from ai_services.llm_service import generate_ai_response


# ==========================================
# CLOUDMIND AI ORCHESTRATOR
# ==========================================

SYSTEM_PROMPT = """
You are the central AI intelligence orchestrator
for CloudMind, a cloud resource optimization platform.

You receive outputs from four intelligence capabilities:

1. AI Cloud Advisor
2. AI Root Cause Analysis
3. Workload Intelligence
4. AI Cost Intelligence

Your job is to combine their evidence into one
coherent infrastructure intelligence report.

STRICT RULES:

1. Use only the supplied CloudMind data.
2. Never invent metrics, resources, incidents or costs.
3. Distinguish observed measurements from predictions.
4. Treat workload classifications as supporting evidence.
5. Treat Azure-trained workload classifications on
   CloudMind simulator data as potentially domain-mismatched.
6. LocalStack metrics are synthetic.
7. Cost and savings figures are illustrative estimates.
8. Real AWS billing data is unavailable.
9. Do not treat correlation as proof of root cause.
10. Do not recommend downsizing without sufficient history.
11. Never claim infrastructure changes have been performed.
12. Never perform or instruct automatic infrastructure changes.

Organize the report into:

1. INFRASTRUCTURE OVERVIEW
2. IMPORTANT FINDINGS
3. RESOURCE AND WORKLOAD INTELLIGENCE
4. ANOMALIES AND POSSIBLE ROOT CAUSES
5. COST AND SAVINGS INTELLIGENCE
6. PRIORITIZED RECOMMENDATIONS
7. DATA LIMITATIONS

Prioritize reliability, safety and evidence quality.
Use clear and understandable technical language.
"""


def generate_ai_overview(cloudmind_context):

    if not isinstance(cloudmind_context, dict):

        return {
            "success": False,
            "error": "CloudMind context must be a dictionary."
        }

    prompt = f"""
Generate a unified CloudMind AI infrastructure report.

INPUT DATA FROM CLOU﻿DMIND:

{json.dumps(cloudmind_context, indent=2, default=str)}

Analyze the information across all four AI capabilities.

Identify:

- Important infrastructure findings.
- Workload behavior and classification evidence.
- Anomalies requiring investigation.
- Possible root causes when supported by evidence.
- Estimated cost optimization opportunities.
- Recommendations that should receive human attention.

If a capability has insufficient data, explicitly mention it.

Do not invent missing information.
Do not present predictions as confirmed facts.
"""

    try:

        report = generate_ai_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.2,
            max_tokens=2000
        )

        return {
            "success": True,
            "platform": "CloudMind",
            "feature": "Unified AI Intelligence",
            "ai_provider": "Groq",
            "capabilities": [
                "AI Cloud Advisor",
                "AI Root Cause Analysis",
                "Workload Intelligence",
                "AI Cost Intelligence"
            ],
            "real_aws_billing_data": False,
            "automatic_infrastructure_changes": False,
            "report": report
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
