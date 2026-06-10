import os
import google.generativeai as genai
from dotenv import load_dotenv
import json

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.5-flash')

def analyze_resume_jd(resume_text: str, jd_text: str) -> dict:
    prompt = f"""
    Analyze the following Resume and Job Description.
    Resume: {resume_text}
    Job Description: {jd_text}

    Provide a JSON response with exactly these keys and value types:
    "extracted_skills_jd": [list of strings],
    "missing_skills": [list of strings],
    "improvement_suggestions": "string with advice",
    "tech_questions": [list of 3 strings],
    "hr_questions": [list of 3 strings],
    "resume_questions": [list of 3 strings]

    Return ONLY valid JSON. Do not wrap in markdown or backticks.
    """
    response = model.generate_content(prompt)
    try:
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:-3]
        elif text.startswith("```"):
            text = text[3:-3]
        return json.loads(text.strip())
    except Exception:
        return {
            "extracted_skills_jd": [],
            "missing_skills": [],
            "improvement_suggestions": "Failed to parse analysis.",
            "tech_questions": [],
            "hr_questions": [],
            "resume_questions": []
        }
