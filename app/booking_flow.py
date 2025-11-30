"""
Booking flow management with intent detection and slot filling
"""
import re
from typing import Dict, Optional, List, Tuple
from datetime import datetime

# Booking slots that need to be collected
REQUIRED_SLOTS = ["name", "email", "phone", "booking_type", "date", "time"]

def is_question_or_query(user_message: str) -> bool:
    """
    Detect if user is asking a question or making a query (not providing booking info)
    
    Args:
        user_message: Current user message
        
    Returns:
        True if it's a question/query, False if it's likely providing information
    """
    message_lower = user_message.lower().strip()
    
    # Question words
    question_starters = ["what", "when", "where", "how", "why", "which", "who", "tell me", "explain", "show me"]
    if any(message_lower.startswith(q) for q in question_starters):
        return True
    
    # Question patterns
    question_patterns = [
        r"what (are|is|do|can|will)",
        r"tell me (about|more)",
        r"show me",
        r"explain",
        r"available",
        r"options",
        r"services",
        r"prices?",
        r"cost",
        r"hours?",
        r"open",
        r"policy",
        r"policies"
    ]
    
    for pattern in question_patterns:
        if re.search(pattern, message_lower):
            return True
    
    return False

def detect_booking_intent(user_message: str, conversation_history: List[Dict]) -> bool:
    """
    Detect if user wants to make a booking
    
    Args:
        user_message: Current user message
        conversation_history: Recent conversation history
        
    Returns:
        True if booking intent detected, False otherwise
    """
    booking_keywords = [
        "book", "booking", "appointment", "schedule", "reserve", 
        "make a booking", "want to book", "need an appointment",
        "book a", "reservation", "available", "slot"
    ]
    
    message_lower = user_message.lower()
    
    # Check for booking keywords
    for keyword in booking_keywords:
        if keyword in message_lower:
            return True
    
    # Check conversation history for booking context
    if conversation_history:
        recent_context = " ".join([msg["content"].lower() for msg in conversation_history[-5:]])
        for keyword in booking_keywords:
            if keyword in recent_context:
                return True
    
    return False

def extract_slot_value(user_message: str, slot_name: str, conversation_history: List[Dict]) -> Optional[str]:
    """
    Extract slot value from user message using pattern matching
    
    Args:
        user_message: Current user message
        slot_name: Name of the slot to extract
        conversation_history: Conversation history for context
        
    Returns:
        Extracted value or None
    """
    message_lower = user_message.lower()
    
    if slot_name == "name":
        # Look for "I'm", "my name is", "call me", etc.
        patterns = [
            r"(?:i'?m|my name is|call me|name is|it'?s)\s+([A-Za-z\s'-]+)",
            r"^([A-Za-z\s'-]+)(?:\s+here|\s+speaking)",
        ]
        for pattern in patterns:
            match = re.search(pattern, message_lower, re.IGNORECASE)
            if match:
                return match.group(1).strip().title()
        
        # If no pattern matches, check if the message looks like a name (2-50 chars, mostly letters/spaces)
        # This handles direct answers like "Shobha Mary" or "John Doe"
        name_candidate = user_message.strip()
        if 2 <= len(name_candidate) <= 50:
            # Check if it's mostly letters, spaces, hyphens, or apostrophes (common in names)
            if re.match(r"^[A-Za-z\s'-]+$", name_candidate):
                # Make sure it's not just common words that aren't names
                common_words = ["yes", "no", "ok", "okay", "sure", "thanks", "thank you", "please"]
                if name_candidate.lower() not in common_words:
                    return name_candidate.strip().title()
    
    elif slot_name == "email":
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(email_pattern, user_message)
        if match:
            return match.group(0)
    
    elif slot_name == "phone":
        # Phone number patterns
        phone_patterns = [
            r'\b\d{10}\b',  # 10 digits
            r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',  # Formatted
            r'\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}',  # International
        ]
        for pattern in phone_patterns:
            match = re.search(pattern, user_message)
            if match:
                return match.group(0).replace(" ", "").replace("-", "").replace(".", "")
    
    elif slot_name == "booking_type":
        # Look for service/class types - be more flexible
        # First, check if the message contains common service indicators
        service_indicators = ["session", "class", "lesson", "tutoring", "tutor", "subject", "course", 
                            "package", "bundle", "service", "appointment", "booking"]
        
        # If message is short and looks like a service name, use it directly
        message_stripped = user_message.strip()
        if 2 <= len(message_stripped) <= 100:
            # Check if it contains service indicators or is a direct answer
            has_indicator = any(ind in message_lower for ind in service_indicators)
            
            # Common patterns
            patterns = [
                r"(?:i want|i'd like|book|need|want)\s+(?:a|an|the)?\s*([A-Za-z\s-]+?)(?:\s+(?:session|class|lesson|tutoring))?",
                r"(?:book|schedule|reserve)\s+(?:a|an)?\s*([A-Za-z\s-]+)",
                r"^([A-Za-z\s-]+?)(?:\s+(?:session|class|lesson))?$",
            ]
            
            for pattern in patterns:
                match = re.search(pattern, message_lower, re.IGNORECASE)
                if match:
                    extracted = match.group(1).strip()
                    if len(extracted) > 1:  # Make sure we got something meaningful
                        return extracted.title()
            
            # If no pattern matches but message looks like a service name, use it
            if has_indicator or len(message_stripped.split()) <= 5:
                # Remove common filler words
                filler_words = ["i", "would", "like", "to", "book", "a", "an", "the", "for", "me", "please"]
                words = [w for w in message_stripped.split() if w.lower() not in filler_words]
                if words:
                    return " ".join(words).title()
        
        # Fallback: return the message if it's reasonable length
        if 2 <= len(message_stripped) <= 50:
            return message_stripped.title()
        
        return None
    
    elif slot_name == "date":
        # Date patterns
        date_patterns = [
            r'\b\d{4}-\d{2}-\d{2}\b',  # YYYY-MM-DD
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',  # MM/DD/YYYY or DD/MM/YYYY
            r'(?:today|tomorrow|next week|next month)',
            r'\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
        ]
        for pattern in date_patterns:
            match = re.search(pattern, message_lower)
            if match:
                date_str = match.group(0)
                # Convert relative dates
                if "today" in date_str:
                    return datetime.now().strftime("%Y-%m-%d")
                elif "tomorrow" in date_str:
                    from datetime import timedelta
                    return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
                return date_str
    
    elif slot_name == "time":
        # Time patterns
        time_patterns = [
            r'\b\d{1,2}:\d{2}\s*(?:am|pm|AM|PM)\b',  # 3:30 PM
            r'\b\d{1,2}:\d{2}\b',  # 15:30
            r'\b\d{1,2}\s*(?:am|pm|AM|PM)\b',  # 3 PM
        ]
        for pattern in time_patterns:
            match = re.search(pattern, message_lower)
            if match:
                return match.group(0)
    
    return None

def get_missing_slots(booking_data: Dict) -> List[str]:
    """
    Get list of missing required slots
    
    Args:
        booking_data: Current booking data dictionary
        
    Returns:
        List of missing slot names
    """
    missing = []
    for slot in REQUIRED_SLOTS:
        if slot not in booking_data or not booking_data[slot]:
            missing.append(slot)
    return missing

def format_slot_question(slot_name: str) -> str:
    """
    Generate a friendly question to ask for a missing slot
    
    Args:
        slot_name: Name of the slot
        
    Returns:
        Question string
    """
    questions = {
        "name": "May I have your name, please?",
        "email": "What's your email address?",
        "phone": "Could you provide your phone number (10 digits, numbers only)?",
        "booking_type": "What service/subject would you like to book? (e.g., Math, Science, English)",
        "start_date": "From when would you like the tutoring to start? You can say things like 'December 5th for 1 week' or 'next Monday for 2 weeks'",
        "duration": "How long would you like the tutoring? (e.g., '1 week', '2 weeks', '1 month')",
        "time_range": "What time period works best for you? (e.g., '10:00 AM to 12:00 PM' or 'Between 3 PM and 5 PM')",
        # Legacy fields
        "date": "What date would you prefer? (Please use format YYYY-MM-DD, e.g., 2025-12-15)",
        "time": "What time would work for you? (Please use format HH:MM, e.g., 14:30 or 2:30 PM)"
    }
    return questions.get(slot_name, f"Please provide {slot_name}")

def validate_slot(slot_name: str, value: str) -> Tuple[bool, str]:
    """
    Validate a slot value with strict validation rules
    
    Args:
        slot_name: Name of the slot
        value: Value to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not value or not value.strip():
        return False, f"{slot_name} cannot be empty"
    
    if slot_name == "email":
        # Strict email validation: must have @ and valid domain
        value = value.strip()
        
        # Check for @ symbol
        if "@" not in value:
            return False, "Please provide a valid email address with @ symbol (e.g., user@example.com)"
        
        # Split by @
        parts = value.split("@")
        if len(parts) != 2:
            return False, "Please provide a valid email address with @ and a domain (e.g., user@example.com)"
        
        local_part, domain = parts
        
        # Validate local part (before @)
        if not local_part or len(local_part) < 1:
            return False, "Email address must have characters before @ symbol"
        
        # Validate domain (after @)
        if not domain or "." not in domain:
            return False, "Please provide a valid email domain (e.g., example.com)"
        
        # Check domain has valid format
        domain_parts = domain.split(".")
        if len(domain_parts) < 2:
            return False, "Please provide a valid email domain (e.g., example.com)"
        
        # Check domain parts are not empty
        for part in domain_parts:
            if not part or len(part) < 1:
                return False, "Please provide a valid email domain (e.g., example.com)"
        
        # Final regex check for valid email format
        email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$'
        if not re.match(email_pattern, value):
            return False, "Please provide a valid email address (e.g., user@example.com)"
    
    elif slot_name == "phone":
        # Strict phone validation: exactly 10 digits, numbers only
        # Remove common separators first
        cleaned = value.replace(" ", "").replace("-", "").replace(".", "").replace("(", "").replace(")", "")
        
        # Extract only digits
        digits_only = re.sub(r'\D', '', cleaned)
        
        # Check if original had any letters or invalid characters
        if re.search(r'[a-zA-Z]', value):
            return False, "Phone number must not contain letters. Please provide numbers only."
        
        # Check exactly 10 digits
        if len(digits_only) != 10:
            if len(digits_only) < 10:
                return False, f"Phone number must be exactly 10 digits. You provided {len(digits_only)} digits."
            else:
                return False, f"Phone number must be exactly 10 digits. You provided {len(digits_only)} digits."
        
        # Check if all characters are digits (after removing common separators)
        if not digits_only.isdigit():
            return False, "Phone number must contain only numbers (0-9)."
    
    elif slot_name == "date" or slot_name == "start_date":
        # Try to parse date
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except:
            # Try other formats
            try:
                datetime.strptime(value, "%m/%d/%Y")
            except:
                return False, "Please provide date in format YYYY-MM-DD (e.g., 2025-12-15)"
    
    elif slot_name == "time" or slot_name == "start_time" or slot_name == "end_time":
        # Basic time validation
        time_pattern = r'^\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?$'
        if not re.match(time_pattern, value.strip()):
            return False, "Please provide time in format HH:MM AM/PM (e.g., 10:00 AM or 14:30)"
            has_indicator = any(ind in message_lower for ind in service_indicators)
            
            # Common patterns
            patterns = [
                r"(?:i want|i'd like|book|need|want)\s+(?:a|an|the)?\s*([A-Za-z\s-]+?)(?:\s+(?:session|class|lesson|tutoring))?",
                r"(?:book|schedule|reserve)\s+(?:a|an)?\s*([A-Za-z\s-]+)",
                r"^([A-Za-z\s-]+?)(?:\s+(?:session|class|lesson))?$",
            ]
            
            for pattern in patterns:
                match = re.search(pattern, message_lower, re.IGNORECASE)
                if match:
                    extracted = match.group(1).strip()
                    if len(extracted) > 1:  # Make sure we got something meaningful
                        return extracted.title()
            
            # If no pattern matches but message looks like a service name, use it
            if has_indicator or len(message_stripped.split()) <= 5:
                # Remove common filler words
                filler_words = ["i", "would", "like", "to", "book", "a", "an", "the", "for", "me", "please"]
                words = [w for w in message_stripped.split() if w.lower() not in filler_words]
                if words:
                    return " ".join(words).title()
        
        # Fallback: return the message if it's reasonable length
        if 2 <= len(message_stripped) <= 50:
            return message_stripped.title()
        
        return None
    
    elif slot_name == "date":
        # Date patterns
        date_patterns = [
            r'\b\d{4}-\d{2}-\d{2}\b',  # YYYY-MM-DD
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',  # MM/DD/YYYY or DD/MM/YYYY
            r'(?:today|tomorrow|next week|next month)',
            r'\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
        ]
        for pattern in date_patterns:
            match = re.search(pattern, message_lower)
            if match:
                date_str = match.group(0)
                # Convert relative dates
                if "today" in date_str:
                    return datetime.now().strftime("%Y-%m-%d")
                elif "tomorrow" in date_str:
                    from datetime import timedelta
                    return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
                return date_str
    
    elif slot_name == "time":
        # Time patterns
        time_patterns = [
            r'\b\d{1,2}:\d{2}\s*(?:am|pm|AM|PM)\b',  # 3:30 PM
            r'\b\d{1,2}:\d{2}\b',  # 15:30
            r'\b\d{1,2}\s*(?:am|pm|AM|PM)\b',  # 3 PM
        ]
        for pattern in time_patterns:
            match = re.search(pattern, message_lower)
            if match:
                return match.group(0)
    
    return None

def get_missing_slots(booking_data: Dict) -> List[str]:
    """
    Get list of missing required slots
    
    Args:
        booking_data: Current booking data dictionary
        
    Returns:
        List of missing slot names
    """
    missing = []
    for slot in REQUIRED_SLOTS:
        if slot not in booking_data or not booking_data[slot]:
            missing.append(slot)
    return missing

def format_slot_question(slot_name: str) -> str:
    """
    Generate a friendly question to ask for a missing slot
    
    Args:
        slot_name: Name of the slot
        
    Returns:
        Question string
    """
    questions = {
        "name": "May I have your name, please?",
        "email": "What's your email address?",
        "phone": "Could you provide your phone number (10 digits, numbers only)?",
        "booking_type": "What service/subject would you like to book? (e.g., Math, Science, English)",
        "start_date": "From when would you like the tutoring to start? You can say things like 'December 5th for 1 week' or 'next Monday for 2 weeks'",
        "duration": "How long would you like the tutoring? (e.g., '1 week', '2 weeks', '1 month')",
        "time_range": "What time period works best for you? (e.g., '10:00 AM to 12:00 PM' or 'Between 3 PM and 5 PM')",
        # Legacy fields
        "date": "What date would you prefer? (Please use format YYYY-MM-DD, e.g., 2025-12-15)",
        "time": "What time would work for you? (Please use format HH:MM, e.g., 14:30 or 2:30 PM)"
    }
    return questions.get(slot_name, f"Please provide {slot_name}")

def validate_slot(slot_name: str, value: str) -> Tuple[bool, str]:
    """
    Validate a slot value with strict validation rules
    
    Args:
        slot_name: Name of the slot
        value: Value to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not value or not value.strip():
        return False, f"{slot_name} cannot be empty"
    
    if slot_name == "email":
        # Strict email validation: must have @ and valid domain
        value = value.strip()
        
        # Check for @ symbol
        if "@" not in value:
            return False, "Please provide a valid email address with @ symbol (e.g., user@example.com)"
        
        # Split by @
        parts = value.split("@")
        if len(parts) != 2:
            return False, "Please provide a valid email address with @ and a domain (e.g., user@example.com)"
        
        local_part, domain = parts
        
        # Validate local part (before @)
        if not local_part or len(local_part) < 1:
            return False, "Email address must have characters before @ symbol"
        
        # Validate domain (after @)
        if not domain or "." not in domain:
            return False, "Please provide a valid email domain (e.g., example.com)"
        
        # Check domain has valid format
        domain_parts = domain.split(".")
        if len(domain_parts) < 2:
            return False, "Please provide a valid email domain (e.g., example.com)"
        
        # Check domain parts are not empty
        for part in domain_parts:
            if not part or len(part) < 1:
                return False, "Please provide a valid email domain (e.g., example.com)"
        
        # Final regex check for valid email format
        email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$'
        if not re.match(email_pattern, value):
            return False, "Please provide a valid email address (e.g., user@example.com)"
    
    elif slot_name == "phone":
        # Strict phone validation: exactly 10 digits, numbers only
        # Remove common separators first
        cleaned = value.replace(" ", "").replace("-", "").replace(".", "").replace("(", "").replace(")", "")
        
        # Extract only digits
        digits_only = re.sub(r'\D', '', cleaned)
        
        # Check if original had any letters or invalid characters
        if re.search(r'[a-zA-Z]', value):
            return False, "Phone number must not contain letters. Please provide numbers only."
        
        # Check exactly 10 digits
        if len(digits_only) != 10:
            if len(digits_only) < 10:
                return False, f"Phone number must be exactly 10 digits. You provided {len(digits_only)} digits."
            else:
                return False, f"Phone number must be exactly 10 digits. You provided {len(digits_only)} digits."
        
        # Check if all characters are digits (after removing common separators)
        if not digits_only.isdigit():
            return False, "Phone number must contain only numbers (0-9)."
    
    elif slot_name == "date" or slot_name == "start_date":
        # Try to parse date
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except:
            # Try other formats
            try:
                datetime.strptime(value, "%m/%d/%Y")
            except:
                return False, "Please provide date in format YYYY-MM-DD (e.g., 2025-12-15)"
    
    elif slot_name == "time" or slot_name == "start_time" or slot_name == "end_time":
        # Basic time validation
        time_pattern = r'^\d{1,2}:\d{2}\s*(?:AM|PM|am|pm)?$'
        if not re.match(time_pattern, value.strip()):
            return False, "Please provide time in format HH:MM AM/PM (e.g., 10:00 AM or 14:30)"
    
    return True, ""

def summarize_booking(booking_data: Dict) -> str:
    """
    Create a summary of booking details for confirmation (enhanced version)
    
    Args:
        booking_data: Complete booking data
        
    Returns:
        Summary string
    """
    # Check if using enhanced fields or legacy fields
    has_enhanced = 'start_date' in booking_data or 'time_range' in booking_data
    
    if has_enhanced:
        # Enhanced booking summary
        summary = f"""
Please confirm your booking details:

Name: {booking_data.get('name', 'N/A')}
Email: {booking_data.get('email', 'N/A')}
Phone: {booking_data.get('phone', 'N/A')}
Service/Subject: {booking_data.get('booking_type', 'N/A')}
Start Date: {booking_data.get('start_date', 'N/A')}
End Date: {booking_data.get('end_date', 'N/A')}
Duration: {booking_data.get('duration', 'N/A')}
Time: {booking_data.get('start_time', 'N/A')} to {booking_data.get('end_time', 'N/A')}

Is this information correct? Please reply with 'yes' to confirm or 'no' to make changes.
"""
    else:
        # Legacy booking summary
        summary = f"""
Please confirm your booking details:

Name: {booking_data.get('name', 'N/A')}
Email: {booking_data.get('email', 'N/A')}
Phone: {booking_data.get('phone', 'N/A')}
Service: {booking_data.get('booking_type', 'N/A')}
Date: {booking_data.get('date', 'N/A')}
Time: {booking_data.get('time', 'N/A')}

Is this information correct? Please reply with 'yes' to confirm or 'no' to make changes.
"""
    return summary


def process_date_duration_response(user_message: str, booking_data: Dict) -> Dict:
    """
    Process user response for date/duration using Gemini AI
    
    Args:
        user_message: User's natural language response
        booking_data: Current booking data
        
    Returns:
        Updated booking data with start_date, end_date, duration
    """
    from app.date_parser import parse_date_duration_with_gemini, calculate_end_date
    
    try:
        start_date, duration_days, duration_text = parse_date_duration_with_gemini(user_message)
        
        if start_date and duration_days and duration_text:
            booking_data['start_date'] = start_date
            booking_data['duration'] = duration_text
            booking_data['duration_days'] = duration_days
            
            # Calculate end date
            end_date = calculate_end_date(start_date, duration_days)
            booking_data['end_date'] = end_date
            
            return booking_data
    except Exception as e:
        print(f"Error processing date/duration: {str(e)}")
    
    return booking_data


def process_time_range_response(user_message: str, booking_data: Dict) -> Dict:
    """
    Process user response for time range
    
    Args:
        user_message: User's response
        booking_data: Current booking data
        
    Returns:
        Updated booking data with start_time and end_time
    """
    from app.date_parser import parse_time_range
    
    try:
        start_time, end_time = parse_time_range(user_message)
        
        if start_time and end_time:
            booking_data['start_time'] = start_time
            booking_data['end_time'] = end_time
            booking_data['time_range'] = f"{start_time} to {end_time}"
            
            return booking_data
    except Exception as e:
        print(f"Error processing time range: {str(e)}")
    
    return booking_data


def extract_enhanced_slot_value(user_message: str, slot_name: str) -> Optional[str]:
    """
    Extract enhanced slot values (start_date, duration, time_range)
    
    Args:
        user_message: User's message
        slot_name: Slot to extract
        
    Returns:
        Extracted value or None
    """
    if slot_name == "start_date" or slot_name == "duration":
        # These are processed together by process_date_duration_response
        # Return a placeholder to indicate user provided something
        if len(user_message.strip()) > 3:
            return "PENDING_PARSE"
    
    elif slot_name == "time_range":
        # This is processed by process_time_range_response
        # Return a placeholder to indicate user provided something
        if len(user_message.strip()) > 3:
            return "PENDING_PARSE"
    
    return None
