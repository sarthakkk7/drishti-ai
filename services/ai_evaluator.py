"""Everything that talks to Gemini."""
from google import genai

from config import MODEL
from models import ApplicantEvaluation


def create_client(api_key):
    return genai.Client(api_key=api_key)


def build_prompt(name, experience, camera, skills, motivation, teamwork):
    # The indentation inside the string keeps the prompt as in Version 1.
    prompt = f"""
        You are an evaluator for Drishti Photography Club.

        Evaluate this applicant fairly.

        Name: {name}
        Photography Experience: {experience}
        Camera: {camera}
        Skills: {skills}
        Motivation: {motivation}
        Teamwork: {teamwork}

        Give scores out of 25 for:

        1. Photography interest
        2. Creativity
        3. Motivation
        4. Teamwork

        Give three strengths and two improvements.

        Provide a final recommendation.

        Do not automatically reject any applicant.
        """

    return prompt


def evaluate_applicant(client, name, experience, camera, skills,
                       motivation, teamwork):
    response = client.interactions.create(
        model=MODEL,
        input=build_prompt(
            name, experience, camera, skills, motivation, teamwork
        ),
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": ApplicantEvaluation.model_json_schema()
        }
    )

    evaluation = ApplicantEvaluation.model_validate_json(response.output_text)

    # Calculate total score in Python
    total_score = (
        evaluation.photography_interest
        + evaluation.creativity
        + evaluation.motivation
        + evaluation.teamwork
    )

    return evaluation, total_score
