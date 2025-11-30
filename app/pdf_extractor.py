"""
PDF extraction utilities using Gemini AI to extract tutoring information
"""
import json
import re
from typing import Dict, List, Optional
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from app.config import GEMINI_API_KEY, GEMINI_MODEL


def extract_tutoring_info_from_pdf(pdf_path: str) -> Dict:
    """
    Extract tutoring information from PDF using Gemini AI
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Dict with courses, batches, pricing, time_slots, days_available, days_off, policies
    """
    try:
        # Load PDF and extract text
        loader = PyPDFLoader(pdf_path)
        documents = loader.load()
        
        # Combine all pages
        full_text = "\n\n".join([doc.page_content for doc in documents])
        
        # Limit text length for Gemini (max ~30k characters)
        if len(full_text) > 30000:
            full_text = full_text[:30000]
        
        # Create structured prompt for Gemini
        prompt = f"""Extract tutoring/educational service information from the following document and return it as a JSON object.

Document text:
{full_text}

Extract the following information:
1. **courses**: List of available courses/subjects (e.g., ["Math", "Science", "English"])
2. **batches**: List of batch information with name, start_date (YYYY-MM-DD), and duration
3. **pricing**: Pricing structure per subject with per_week and per_month costs
4. **time_slots**: Available time slots with name, start time, and end time
5. **days_available**: List of days when tutoring is available (e.g., ["Monday", "Tuesday"])
6. **days_off**: List of days when tutoring is NOT available (e.g., ["Saturday", "Sunday"])
7. **policies**: Object with trial_period, cancellation, and rescheduling policies

Return ONLY a JSON object in this exact format:
{{
    "courses": ["Math", "Science", "English"],
    "batches": [
        {{"name": "Batch A", "start_date": "2025-12-01", "duration": "4 weeks"}},
        {{"name": "Batch B", "start_date": "2025-12-15", "duration": "2 weeks"}}
    ],
    "pricing": {{
        "Math": {{"per_week": 100, "per_month": 350}},
        "Science": {{"per_week": 120, "per_month": 400}}
    }},
    "time_slots": [
        {{"name": "Morning", "start": "9:00 AM", "end": "12:00 PM"}},
        {{"name": "Afternoon", "start": "2:00 PM", "end": "5:00 PM"}}
    ],
    "days_available": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
    "days_off": ["Saturday", "Sunday"],
    "policies": {{
        "trial_period": "1 week trial available",
        "cancellation": "24 hours notice required",
        "rescheduling": "Free rescheduling up to 2 times"
    }}
}}

If information is not found in the document, use reasonable defaults for a tutoring service.
Return ONLY the JSON, no other text."""

        # Initialize Gemini
        llm = ChatGoogleGenerativeAI(
            google_api_key=GEMINI_API_KEY,
            model=GEMINI_MODEL,
            temperature=0.1  # Low temperature for consistent extraction
        )
        
        # Get response
        messages = [HumanMessage(content=prompt)]
        response = llm.invoke(messages)
        response_text = response.content.strip()
        
        # Extract JSON from response (handle markdown code blocks)
        if "```json" in response_text:
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            if json_match:
                response_text = json_match.group(1)
        elif "```" in response_text:
            json_match = re.search(r'```\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            if json_match:
                response_text = json_match.group(1)
        
        # Parse JSON
        extracted_data = json.loads(response_text)
        
        # Validate and set defaults if needed
        return validate_and_fill_defaults(extracted_data)
        
    except Exception as e:
        print(f"Error extracting PDF info with Gemini: {str(e)}")
        # Return default structure
        return get_default_tutoring_info()


def validate_and_fill_defaults(data: Dict) -> Dict:
    """
    Validate extracted data and fill in defaults if needed
    
    Args:
        data: Extracted data from Gemini
        
    Returns:
        Validated data with defaults
    """
    defaults = get_default_tutoring_info()
    
    # Ensure all required keys exist
    for key in defaults.keys():
        if key not in data or not data[key]:
            data[key] = defaults[key]
    
    # Validate courses is a list
    if not isinstance(data.get("courses"), list):
        data["courses"] = defaults["courses"]
    
    # Validate batches is a list of dicts
    if not isinstance(data.get("batches"), list):
        data["batches"] = defaults["batches"]
    
    # Validate pricing is a dict
    if not isinstance(data.get("pricing"), dict):
        data["pricing"] = defaults["pricing"]
    
    # Validate time_slots is a list
    if not isinstance(data.get("time_slots"), list):
        data["time_slots"] = defaults["time_slots"]
    
    # Validate days_available is a list
    if not isinstance(data.get("days_available"), list):
        data["days_available"] = defaults["days_available"]
    
    # Validate days_off is a list
    if not isinstance(data.get("days_off"), list):
        data["days_off"] = defaults["days_off"]
    
    # Validate policies is a dict
    if not isinstance(data.get("policies"), dict):
        data["policies"] = defaults["policies"]
    
    return data


def get_default_tutoring_info() -> Dict:
    """
    Get default tutoring information structure
    
    Returns:
        Default tutoring info dict
    """
    return {
        "courses": ["Math", "Science", "English", "Physics", "Chemistry"],
        "batches": [
            {"name": "Morning Batch", "start_date": "2025-12-01", "duration": "4 weeks"},
            {"name": "Evening Batch", "start_date": "2025-12-01", "duration": "4 weeks"},
            {"name": "Weekend Batch", "start_date": "2025-12-07", "duration": "2 weeks"}
        ],
        "pricing": {
            "Math": {"per_week": 100, "per_month": 350},
            "Science": {"per_week": 120, "per_month": 400},
            "English": {"per_week": 90, "per_month": 300},
            "Physics": {"per_week": 120, "per_month": 400},
            "Chemistry": {"per_week": 120, "per_month": 400}
        },
        "time_slots": [
            {"name": "Morning", "start": "9:00 AM", "end": "12:00 PM"},
            {"name": "Afternoon", "start": "2:00 PM", "end": "5:00 PM"},
            {"name": "Evening", "start": "6:00 PM", "end": "8:00 PM"}
        ],
        "days_available": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        "days_off": ["Saturday", "Sunday"],
        "policies": {
            "trial_period": "1 week trial available for all courses",
            "cancellation": "24 hours advance notice required for cancellation",
            "rescheduling": "Free rescheduling allowed up to 2 times per month"
        }
    }


def format_tutoring_info_for_display(tutoring_info: Dict) -> str:
    """
    Format tutoring information for display in chat
    
    Args:
        tutoring_info: Tutoring information dict
        
    Returns:
        Formatted string for display
    """
    output = "**Available Tutoring Services:**\n\n"
    
    # Courses
    output += "**Courses:**\n"
    for course in tutoring_info.get("courses", []):
        pricing = tutoring_info.get("pricing", {}).get(course, {})
        per_week = pricing.get("per_week", "N/A")
        output += f"- {course}: ${per_week}/week\n"
    
    output += "\n**Available Time Slots:**\n"
    for slot in tutoring_info.get("time_slots", []):
        output += f"- {slot['name']}: {slot['start']} - {slot['end']}\n"
    
    output += f"\n**Days Available:** {', '.join(tutoring_info.get('days_available', []))}\n"
    output += f"**Days Off:** {', '.join(tutoring_info.get('days_off', []))}\n"
    
    output += "\n**Policies:**\n"
    policies = tutoring_info.get("policies", {})
    output += f"- Trial Period: {policies.get('trial_period', 'N/A')}\n"
    output += f"- Cancellation: {policies.get('cancellation', 'N/A')}\n"
    output += f"- Rescheduling: {policies.get('rescheduling', 'N/A')}\n"
    
    return output
