import google.generativeai as genai
from django.conf import settings
import json

genai.configure(api_key=settings.GEMINI_API_KEY)

def generate_learning_plan(goal, duration_weeks, hours_per_week):
    model = genai.GenerativeModel('gemini-pro')

    prompt = f"""
    Create a detailed, week-by-week learning plan for a beginner trying to learn '{goal}'.
    The user wants to study for {duration_weeks} weeks, committing {hours_per_week} hours per week.

    For each week, provide:
    1.  A clear set of topics to cover.
    2.  A list of 2-3 specific, high-quality online learning resources (articles, videos, or documentation) with their full URLs. For each resource, provide a title and the URL.
    3.  A list of 2-3 practical exercises or small projects to reinforce the concepts learned. For each exercise, provide a question.

    Structure the output as a JSON object with the following format:
    {{
      "title": "Your Learning Plan Title",
      "description": "A brief overview of the plan.",
      "weekly_plan": [
        {{
          "week": 1,
          "topics": ["Topic 1", "Topic 2"],
          "resources": [
            {{"title": "Resource Title 1", "url": "http://example.com/resource1", "type": "article"}},
            {{"title": "Resource Title 2", "url": "http://example.com/resource2", "type": "video"}}
          ],
          "exercises": [
            {{"question": "Exercise question 1"}},
            {{"question": "Exercise question 2"}}
          ]
        }}
      ]
    }}
    """

    try:
        response = model.generate_content(prompt)
        # The response text might be in a markdown block, so we need to clean it
        cleaned_response_text = response.text.strip().replace('```json', '').replace('```', '').strip()
        plan_data = json.loads(cleaned_response_text)
        return plan_data
    except Exception as e:
        print(f"An error occurred while generating the plan: {e}")
        # Return a fallback or error structure
        return {
            "title": "Error Generating Plan",
            "description": "Could not generate a learning plan. Please try again.",
            "weekly_plan": []
        }
