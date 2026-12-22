
import os
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel
from typing import List

# 1. Define the evaluation structure
class ApplicantEvaluation(BaseModel):
    name: str
    photography_interest: int
    creativity: int
    motivation: int
    teamwork: int
    total_score: int
    strengths: List[str]
    improvements: List[str]
    recommendation: str


# 2. Connect to Gemini
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env")

client = genai.Client(api_key=api_key)


# 3. Applicant information and evaluation prompt
prompt = """
You are an evaluator for Drishti Photography Club.

Evaluate this applicant:

Name: Rahul
Photography Experience: 1 year
Camera: Smartphone
Skills: Portrait photography, mobile editing
Motivation: I love capturing moments and telling stories
Teamwork: Has participated in college events.

Give scores out of 25 for:
1. Photography interest
2. Creativity
3. Motivation
4. Teamwork

Calculate the total score out of 100.
Provide three strengths, two improvements,
and a final recommendation.

Be fair and explain your evaluation.
Do not automatically reject applicants.
"""


# 4. Request structured evaluation
print("Sending evaluation request to Gemini...")

try:
    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": ApplicantEvaluation.model_json_schema()
        }
    )

    evaluation = ApplicantEvaluation.model_validate_json(
        response.output_text
    )

    print("\n--- STRUCTURED APPLICANT EVALUATION ---")
    print(evaluation.model_dump_json(indent=4))

except Exception as e:
    print("Error:", e)
