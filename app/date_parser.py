"""
Date and duration parsing utilities using Gemini AI
"""
import re
import json
from datetime import datetime, timedelta
from typing import Tuple, Optional, Dict
from dateutil import parser as date_parser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from app.config import GEMINI_API_KEY, GEMINI_MODEL


def parse_date_duration_with_gemini(user_message: str) -> Tuple[Optional[str], Optional[int], Optional[str]]:
    """
    Parse natural language date and duration using Gemini AI
    
    Args:
        user_message: User's natural language input (e.g., "December 5th for 1 week")
        
    Returns:
        Tuple of (start_date, duration_days, duration_text)
        Example: ("2025-12-05", 7, "1 week")
    """
    try:
        # Get current date for context
        current_date = datetime.now().strftime("%Y-%m-%d")
        current_day = datetime.now().strftime("%A, %B %d, %Y")
        
        # Create prompt for Gemini
        prompt = f"""Parse the following user message and extract the start date and duration for a tutoring booking.

Current date: {current_day} ({current_date})

User message: "{user_message}"

Extract:
1. Start date - convert to YYYY-MM-DD format
2. Duration in days (convert weeks/months to days: 1 week = 7 days, 1 month = 30 days)
3. Duration text (keep original like "1 week", "2 weeks", "1 month")

Return ONLY a JSON object in this exact format:
{{
    "start_date": "YYYY-MM-DD",
    "duration_days": number,
    "duration_text": "text"
}}

Examples:
- "December 5th for 1 week" → {{"start_date": "2025-12-05", "duration_days": 7, "duration_text": "1 week"}}
- "next Monday for 2 weeks" → {{"start_date": "2025-12-02", "duration_days": 14, "duration_text": "2 weeks"}}
- "Starting January 1st, one month" → {{"start_date": "2026-01-01", "duration_days": 30, "duration_text": "1 month"}}

Return ONLY the JSON, no other text."""

        # Initialize Gemini
        llm = ChatGoogleGenerativeAI(
            google_api_key=GEMINI_API_KEY,
            model=GEMINI_MODEL,
            temperature=0.1  # Low temperature for consistent parsing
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
        parsed = json.loads(response_text)
        
        start_date = parsed.get("start_date")
        duration_days = parsed.get("duration_days")
        duration_text = parsed.get("duration_text")
        
        # Validate start_date format
        if start_date:
            try:
                datetime.strptime(start_date, "%Y-%m-%d")
            except:
                return None, None, None
        
        return start_date, duration_days, duration_text
        
    except Exception as e:
        print(f"Error parsing date/duration with Gemini: {str(e)}")
        # Fallback to simple regex parsing
        return fallback_parse_date_duration(user_message)


def fallback_parse_date_duration(user_message: str) -> Tuple[Optional[str], Optional[int], Optional[str]]:
    """
    Fallback parser using regex when Gemini fails
    
    Args:
        user_message: User's message
        
    Returns:
        Tuple of (start_date, duration_days, duration_text)
    """
    try:
        message_lower = user_message.lower()
        
        # Extract duration
        duration_days = None
        duration_text = None
        
        # Week patterns
        week_match = re.search(r'(\d+)\s*weeks?', message_lower)
        if week_match:
            weeks = int(week_match.group(1))
            duration_days = weeks * 7
            duration_text = f"{weeks} week{'s' if weeks > 1 else ''}"
        
        # Month patterns
        month_match = re.search(r'(\d+|one|two|three)\s*months?', message_lower)
        if month_match and not duration_days:
            month_text = month_match.group(1)
            months = 1 if month_text == "one" else (2 if month_text == "two" else (3 if month_text == "three" else int(month_text)))
            duration_days = months * 30
            duration_text = f"{months} month{'s' if months > 1 else ''}"
        
        # Extract date
        start_date = None
        
        # Try to find date patterns
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{1,2}/\d{1,2}/\d{4}',  # MM/DD/YYYY
            r'(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}(?:st|nd|rd|th)?',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, message_lower)
            if match:
                date_str = match.group(0)
                try:
                    parsed_date = date_parser.parse(date_str, fuzzy=True)
                    # If year not specified, assume current or next year
                    if parsed_date.year == 1900:  # Default year from parser
                        current_year = datetime.now().year
                        parsed_date = parsed_date.replace(year=current_year)
                        if parsed_date < datetime.now():
                            parsed_date = parsed_date.replace(year=current_year + 1)
                    start_date = parsed_date.strftime("%Y-%m-%d")
                    break
                except:
                    continue
        
        # Handle relative dates
        if not start_date:
            if "next monday" in message_lower:
                today = datetime.now()
                days_ahead = 0 - today.weekday() + 7  # Next Monday
                start_date = (today + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
            elif "next week" in message_lower:
                start_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            elif "tomorrow" in message_lower:
                start_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        return start_date, duration_days, duration_text
        
    except Exception as e:
        print(f"Error in fallback parser: {str(e)}")
        return None, None, None


def parse_time_range(user_message: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Parse time range from user message
    
    Args:
        user_message: User's message (e.g., "10:00 AM to 12:00 PM")
        
    Returns:
        Tuple of (start_time, end_time)
    """
    try:
        message_lower = user_message.lower()
        
        # Patterns for time ranges
        patterns = [
            r'(\d{1,2}:\d{2}\s*(?:am|pm)?)\s*(?:to|-|until|till)\s*(\d{1,2}:\d{2}\s*(?:am|pm)?)',
            r'between\s+(\d{1,2}:\d{2}\s*(?:am|pm)?)\s+and\s+(\d{1,2}:\d{2}\s*(?:am|pm)?)',
            r'from\s+(\d{1,2}:\d{2}\s*(?:am|pm)?)\s+(?:to|-|until)\s+(\d{1,2}:\d{2}\s*(?:am|pm)?)',
            r'(\d{1,2})\s*(?:am|pm)?\s*(?:to|-)\s*(\d{1,2})\s*(?:am|pm)?',  # "9 to 11" or "9am to 11am"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message_lower, re.IGNORECASE)
            if match:
                start_time = match.group(1).strip()
                end_time = match.group(2).strip()
                
                # Normalize time format
                start_time = normalize_time(start_time)
                end_time = normalize_time(end_time)
                
                return start_time, end_time
        
        # Handle "morning", "afternoon", "evening" keywords
        if "morning" in message_lower:
            return "9:00 AM", "12:00 PM"
        elif "afternoon" in message_lower:
            return "2:00 PM", "5:00 PM"
        elif "evening" in message_lower:
            return "6:00 PM", "8:00 PM"
        
        return None, None
        
    except Exception as e:
        print(f"Error parsing time range: {str(e)}")
        return None, None


def normalize_time(time_str: str) -> str:
    """
    Normalize time string to consistent format
    
    Args:
        time_str: Time string (e.g., "10", "10am", "10:00", "10:00 AM")
        
    Returns:
        Normalized time string (e.g., "10:00 AM")
    """
    try:
        time_str = time_str.strip()
        
        # If just a number, add :00 and AM/PM
        if re.match(r'^\d{1,2}$', time_str):
            hour = int(time_str)
            if hour < 12:
                return f"{hour}:00 AM"
            else:
                return f"{hour}:00 PM"
        
        # If number with am/pm but no colon
        match = re.match(r'^(\d{1,2})\s*(am|pm)$', time_str, re.IGNORECASE)
        if match:
            hour = match.group(1)
            period = match.group(2).upper()
            return f"{hour}:00 {period}"
        
        # If has colon but no AM/PM
        match = re.match(r'^(\d{1,2}):(\d{2})$', time_str)
        if match:
            hour = int(match.group(1))
            minute = match.group(2)
            if hour < 12:
                return f"{hour}:{minute} AM"
            else:
                return f"{hour}:{minute} PM"
        
        # If already in good format, just uppercase AM/PM
        match = re.match(r'^(\d{1,2}):(\d{2})\s*(am|pm)$', time_str, re.IGNORECASE)
        if match:
            hour = match.group(1)
            minute = match.group(2)
            period = match.group(3).upper()
            return f"{hour}:{minute} {period}"
        
        return time_str
        
    except:
        return time_str


def calculate_end_date(start_date: str, duration_days: int) -> str:
    """
    Calculate end date from start date and duration
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        duration_days: Duration in days
        
    Returns:
        End date in YYYY-MM-DD format
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = start + timedelta(days=duration_days)
        return end.strftime("%Y-%m-%d")
    except:
        return start_date
