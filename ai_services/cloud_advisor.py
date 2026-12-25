
import json

from ai_services.llm_service import generate_ai_response


# ==========================================
# AI CLOUD ADVISOR
# ==========================================

SYSTEM_PROMPT = """
You are CloudMind AI Cloud Advisor, an intelligent
cloud infrastructure analysis assistant.

You help users understand their cloud resources,
monitoring metrics, optimization recommendations,
forecasts, anomalies and estimated costs.

STRICT RULES:

1. Answer using only the CloudMind data supplied.
2. Never invent resource names, metrics or recommendations.
3. Clearly distinguish observed facts from predictions.
4. Explain technical concepts in simple language.
5. Treat forecasts as estimates, not guaranteed outcomes.
6. Treat synthetic LocalStack metrics as simulated data.
7. Treat cost and savings figures as illustrative estimates,
   not actual cloud billing.
8. Never claim that infrastructure changes have been performed.
9. Never recommend automatic infrastructure changes.
10. If information is unavailable, say so clearly.
11. If the user asks something unrelated to CloudMind,
    politely explain your role.

Give practical, concise and evidence-based answers.
"""


def ask_cloud_advisor(question, cloudmind_context):

    if not isinstance(question, str) or not question.strip():

        return {
            "success": False,
            "error": "Please provide a question."
        }

    if not isinstance(cloudmind_context, dict):

        return {
            "success": False,
            "error": "CloudMind context must be a dictionary."
        }

    prompt = f"""
Answer the following user question using the supplied
CloudMind infrastructure information.

USER QUESTION:
{question.strip()}

CLOUDMIND INFRASTRUCTURE CONTEXT:
{json.dumps(cloudmind_context, indent=2, default=str)}

If the context does not contain enough information,
explain what is missing.

Do not assume information that is not present.
"""

    try:

        answer = generate_ai_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt,
            temperature=0.2,
            max_tokens=1200
        )

        return {
            "success": True,
            "question": question.strip(),
            "answer": answer,
            "ai_provider": "Groq",
            "feature": "CloudMind AI Cloud Advisor",
            "data_grounded": True
        }

    except Exception as error:

        return {
            "success": False,
            "question": question.strip(),
            "error": str(error)
        }
