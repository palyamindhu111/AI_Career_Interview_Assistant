from backend.chatbot import get_ai_response


def career_agent(skills):

    prompt = (
        "You are an AI Career Agent. "
        "Analyze the candidate's skills: "
        + skills
        + ". Recommend 3 suitable fresher job roles. "
        "For each role, suggest important skills to learn "
        "and one practical project. "
        "Use simple English."
    )

    result = get_ai_response(prompt)

    return result