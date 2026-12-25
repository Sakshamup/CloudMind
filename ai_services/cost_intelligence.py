
import json

from ai_services.llm_service import generate_ai_response


# ==========================================
# AI COST INTELLIGENCE
# ==========================================

SYSTEM_PROMPT = """
You are CloudMind AI Cost Intelligence.

Your responsibility is to explain cloud infrastructure
costs, estimated savings and cost optimization opportunities.

STRICT RULES:

1. Use only the cost and infrastructure data provided.
2. Never invent prices, billing records or savings.
3. CloudMind currently uses illustrative pricing.
4. Real AWS billing data is not connected.
5. Clearly label all costs and savings as estimates.
6. Never present illustrative estimates as actual charges.
7. Explain which resources contribute to potential waste.
8. Distinguish actual measurements from estimated costs.
9. Explain uncertainty and insufficient historical data.
10. Never claim that cost savings have already occurred.
11. Never perform infrastructure changes.
12. Do not recommend reducing resources when evidence
    is insufficient.

Provide practical, understandable cost analysis.
"""


def analyze_cloud_costs(cost_context):

    if not isinstance(cost_context, dict):

        return {
            "success": False,
            "error": "Cost context must be a dictionary."
        }

    prompt = f"""
Analyze the following CloudMind cost information.

CLOUD COST DATA:

{json.dumps(cost_context, indent=2, default=str)}

Provide the following:

1. COST OVERVIEW
   Explain the available cost information.

2. RESOURCE WASTAGE
   Identify resources with evidence of possible underutilization.

3. SAVINGS OPPORTUNITIES
   Explain available estimated savings opportunities.

4. COST RISKS
   Identify potential capacity or spending risks.

5. RECOMMENDATIONS
   Provide practical advisory recommendations.

6. DATA LIMITATIONS
   Explain missing billing data, insufficient history,
   or other limitations.

Do not invent missing values.
If no savings are available, explain why.
"""

    try:

        answer = generate_ai_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.2,
            max_tokens=1500
        )

        return {
            "success": True,
            "feature": "CloudMind AI Cost Intelligence",
            "ai_provider": "Groq",
            "billing_data_type": "Illustrative estimates",
            "real_aws_billing_data": False,
            "analysis": answer
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


def generate_cost_report(cost_context):

    if not isinstance(cost_context, dict):

        return {
            "success": False,
            "error": "Cost context must be a dictionary."
        }

    prompt = f"""
Create a structured CloudMind cloud cost report.

CLOUD COST INFORMATION:

{json.dumps(cost_context, indent=2, default=str)}

Include:

- Executive summary
- Cost optimization findings
- Potential resource wastage
- Estimated savings opportunities
- Capacity and spending risks
- Recommended next steps
- Data limitations

Use only supplied information.

Clearly state that the figures are illustrative estimates
and that real AWS billing data is unavailable.

Do not invent financial values.
"""

    try:

        report = generate_ai_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.2,
            max_tokens=1800
        )

        return {
            "success": True,
            "feature": "CloudMind AI Cost Report",
            "billing_data_type": "Illustrative estimates",
            "real_aws_billing_data": False,
            "report": report
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
