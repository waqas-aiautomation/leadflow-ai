
import json
from google import genai

from config import GEMINI_API_KEY


if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from the environment.")

client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def analyze_lead(name, business, budget, requirement):

    prompt = f"""
You are an AI sales qualification analyst.

Analyze the following potential customer.

Customer name: {name}
Business name: {business}
Monthly budget in USD: {budget}
Customer requirement: {requirement}

Evaluate the customer based only on the information provided.

Return ONLY valid JSON in this exact structure:

{{
    "summary": "Brief summary of the customer's needs",
    "buying_intent": "High, Medium, or Low",
    "urgency": "High, Medium, or Low",
    "recommended_service": "Recommended service",
    "reasoning": "Explain your assessment briefly"
}}

Do not invent customer information.
If information is missing, mention that in the summary.
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        result = json.loads(response.text)

        return result

    except json.JSONDecodeError:
        raise ValueError("AI returned an invalid response format.")

    except Exception as error:
        raise RuntimeError(f"AI lead analysis failed: {error}")

def generate_follow_up_message(
    name,
    business,
    budget,
    requirement,
    ai_analysis
):
    """Generate a personalized sales follow-up email."""

    prompt = f"""
You are a professional sales communication assistant.

Write a personalized follow-up email for this potential customer.

Customer name: {name}
Business name: {business}
Monthly budget: ${budget} USD
Customer requirements: {requirement}

AI qualification:
Buying intent: {ai_analysis.get("buying_intent", "Unknown")}
Urgency: {ai_analysis.get("urgency", "Unknown")}
Recommended service: {ai_analysis.get("recommended_service", "Not available")}

Instructions:
1. Address the customer by their first name.
2. Thank them for sharing their business requirements.
3. Mention their actual business needs.
4. Explain briefly how the recommended service may help.
5. Invite them to discuss the next steps.
6. Use a professional, friendly sales tone.
7. Do not invent company achievements, prices, promises, or facts.
8. Keep the email between 100 and 150 words.
9. Return only the email, including a suitable subject line.
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        message = (response.text or "").strip()

        if not message:
            raise ValueError("AI returned an empty follow-up message.")

        return message

    except Exception as error:
        raise RuntimeError(
            f"Follow-up message generation failed: {error}"
        )
