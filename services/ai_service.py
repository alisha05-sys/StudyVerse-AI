from google import genai
from config import Config

#create gemini client 
client = genai.Client(api_key=Config.GEMINI_API_KEY)

def test_gemini():
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents= "Say hello to the StudyVerse AI projects!"
    )

    return response.text

def generate_study_plan(subject, exam_date, current_level, daily_hours, topics, goal):

    prompt = f"""
    Create a personalized study plan for a student.

    Subject: {subject}
    Exam Date: {exam_date}
    Current Level: {current_level}
    Daily Study Hours: {daily_hours}
    Topics: {topics}
    Goal: {goal}

    Create a practical and realistic study plan.
    Include:
    1. Daily study schedule
    2. Topics to study
    3. Recommended time for each topic
    4. Revision strategy
    5. Practice or assessment suggestions

    Keep the plan clear and easy for a student to follow.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text