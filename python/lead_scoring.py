
def calculate_lead_score(budget, requirement, ai_analysis):
    """
    Calculate a lead score from 0 to 100.

    Factors:
    Budget: 40 points
    Buying intent: 30 points
    Urgency: 20 points
    Requirement detail: 10 points
    """

    score = 0

    # 1. Budget scoring (maximum 40 points)
    budget = float(budget)

    if budget >= 2000:
        score += 40
    elif budget >= 1000:
        score += 32
    elif budget >= 500:
        score += 24
    elif budget >= 200:
        score += 15
    elif budget > 0:
        score += 8

    # 2. Buying intent scoring (maximum 30 points)
    buying_intent = ai_analysis.get("buying_intent", "").strip().lower()

    intent_points = {
        "high": 30,
        "medium": 20,
        "low": 10
    }

    if buying_intent not in intent_points:
        raise ValueError("Invalid buying intent returned by AI.")

    score += intent_points[buying_intent]

    # 3. Urgency scoring (maximum 20 points)
    urgency = ai_analysis.get("urgency", "").strip().lower()

    urgency_points = {
        "high": 20,
        "medium": 12,
        "low": 5
    }

    if urgency not in urgency_points:
        raise ValueError("Invalid urgency returned by AI.")

    score += urgency_points[urgency]

    # 4. Requirement detail scoring (maximum 10 points)
    requirement_length = len(requirement.strip())

    if requirement_length >= 100:
        score += 10
    elif requirement_length >= 40:
        score += 7
    elif requirement_length > 0:
        score += 4

    # Determine lead category
    if score >= 70:
        status = "Hot"
    elif score >= 40:
        status = "Warm"
    else:
        status = "Cold"

    return {
        "lead_score": score,
        "lead_status": status
    }
