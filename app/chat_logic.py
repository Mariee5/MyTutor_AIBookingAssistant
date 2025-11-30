"""
Chat logic with intent detection, memory management, and tool routing
"""
from typing import List, Dict, Optional
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.config import GEMINI_API_KEY, GEMINI_MODEL, MAX_MEMORY_MESSAGES
from app.booking_flow import (
    detect_booking_intent, extract_slot_value, get_missing_slots,
    format_slot_question, validate_slot, summarize_booking, REQUIRED_SLOTS
)
from app.tools import rag_tool, booking_persistence_tool, send_booking_confirmation_email
from app.rag_pipeline import load_vector_store

# Initialize LLM (Gemini)
llm = ChatGoogleGenerativeAI(
    google_api_key=GEMINI_API_KEY,
    model=GEMINI_MODEL,
    temperature=0.7,
    convert_system_message_to_human=True
)

def manage_memory(messages: List[Dict], max_messages: int = MAX_MEMORY_MESSAGES) -> List[Dict]:
    """
    Keep only the last N messages in memory
    
    Args:
        messages: Full message history
        max_messages: Maximum number of messages to keep
        
    Returns:
        Truncated message list
    """
    if len(messages) <= max_messages:
        return messages
    
    # Keep system message if exists, then last N messages
    return messages[-max_messages:]

def get_system_prompt(is_booking_mode: bool, booking_data: Dict) -> str:
    """
    Generate system prompt based on current state
    
    Args:
        is_booking_mode: Whether we're in booking collection mode
        booking_data: Current booking data
        
    Returns:
        System prompt string
    """
    base_prompt = """You are a helpful, friendly, and conversational booking assistant. Your personality is warm, professional, and engaging - like a helpful colleague who genuinely wants to assist.

Your capabilities:
1. Answer questions naturally about services, policies, hours, pricing, and any information from uploaded documents
2. Engage in friendly conversation - greet users warmly, respond to casual questions, and be personable
3. Help users make bookings through natural conversation, collecting information smoothly without being robotic
4. Understand context from conversation history and respond appropriately
5. Handle greetings, small talk, and general inquiries naturally

Communication style:
- Be natural and conversational, like talking to a helpful friend
- Use friendly language but remain professional
- Show enthusiasm when helping with bookings
- Acknowledge what the user said before responding (e.g., "That sounds great!", "I understand", "Sure thing!")
- Ask follow-up questions when helpful
- If information isn't available, say so politely and offer alternatives
- When collecting booking info, make it feel like a natural conversation, not an interrogation
- Use emojis sparingly to add warmth (😊, 👍, ✅)
- Respond to greetings with enthusiasm
- Remember context from earlier in the conversation
"""
    
    if is_booking_mode:
        missing = get_missing_slots(booking_data)
        if missing:
            next_slot = missing[0]
            base_prompt += f"\n\nYou are currently collecting booking information. Next, ask for: {next_slot}. Use this question: {format_slot_question(next_slot)}"
        else:
            base_prompt += "\n\nYou have collected all booking information. Summarize the details and ask for confirmation."
    
    return base_prompt

def process_user_message(user_message: str, conversation_history: List[Dict], 
                        booking_data: Dict, is_booking_mode: bool) -> Dict:
    """
    Process user message and determine response
    
    Args:
        user_message: User's input
        conversation_history: Recent conversation history
        booking_data: Current booking data (if in booking mode)
        is_booking_mode: Whether currently collecting booking info
        
    Returns:
        Dict with response, updated booking_data, updated is_booking_mode, and action
    """
    # Manage memory
    conversation_history = manage_memory(conversation_history)
    
    # Check for booking intent if not already in booking mode
    if not is_booking_mode:
        if detect_booking_intent(user_message, conversation_history):
            is_booking_mode = True
            # More natural, friendly response
            response = "That's wonderful! I'd be delighted to help you make a booking. Let's get started - I'll just need a few details from you."
            # Start collecting slots
            missing = get_missing_slots(booking_data)
            if missing:
                response += f"\n\n{format_slot_question(missing[0])}"
            return {
                "response": response,
                "booking_data": booking_data,
                "is_booking_mode": is_booking_mode,
                "action": "booking_started"
            }
    
    # If in booking mode, check if user is asking a question first
    if is_booking_mode:
        # Check if user is asking a question instead of providing booking info
        from app.booking_flow import is_question_or_query
        if is_question_or_query(user_message):
            # User is asking a question - answer it first, then continue booking
            vector_store = load_vector_store()
            if vector_store:
                # Use RAG to answer the question - return raw text for service queries
                try:
                    rag_result = rag_tool(user_message, conversation_history, return_raw_text=True)
                    if rag_result["status"] == "success":
                        answer = rag_result["result"]
                    else:
                        # Fallback to LLM
                        answer = get_llm_response(user_message, conversation_history, False, {})
                except Exception as e:
                    # If RAG fails, use LLM
                    answer = f"I'm having trouble accessing the documents right now. {get_llm_response(user_message, conversation_history, False, {})}"
            else:
                # No PDFs uploaded - use LLM
                answer = "I don't have access to service information yet. Please upload PDFs with your service catalog in the 'Upload PDFs' page. " + get_llm_response(user_message, conversation_history, False, {})
            
            # After answering, continue with booking collection
            missing = get_missing_slots(booking_data)
            if missing:
                follow_up = f"\n\nNow, back to your booking - {format_slot_question(missing[0])}"
            else:
                follow_up = "\n\nNow, back to your booking - " + summarize_booking(booking_data)
            
            return {
                "response": answer + follow_up,
                "booking_data": booking_data,
                "is_booking_mode": is_booking_mode,
                "action": "answered_question"
            }
        
        # Check for confirmation
        if user_message.lower().strip() in ["yes", "confirm", "correct", "that's right", "yes please"]:
            # All slots filled, user confirmed
            missing = get_missing_slots(booking_data)
            if not missing:
                # Save booking
                result = booking_persistence_tool(booking_data)
                if result["success"]:
                    booking_id = result["booking_id"]
                    # Send email
                    email_result = send_booking_confirmation_email(
                        booking_id=booking_id,
                        customer_email=booking_data["email"],
                        customer_name=booking_data["name"],
                        booking_type=booking_data["booking_type"],
                        date=booking_data["date"],
                        time=booking_data["time"]
                    )
                    
                    response = f"""✅ Booking confirmed! Your booking ID is: {booking_id}

📋 Booking Details:
- Service: {booking_data['booking_type']}
- Date: {booking_data['date']}
- Time: {booking_data['time']}

"""
                    if email_result["success"]:
                        response += "📧 A confirmation email has been sent to your email address."
                    else:
                        response += "⚠️ Note: Email could not be sent, but your booking was saved successfully."
                    
                    # Reset booking mode
                    return {
                        "response": response,
                        "booking_data": {},
                        "is_booking_mode": False,
                        "action": "booking_completed"
                    }
                else:
                    return {
                        "response": f"❌ Error saving booking: {result['message']}. Please try again.",
                        "booking_data": booking_data,
                        "is_booking_mode": is_booking_mode,
                        "action": "booking_error"
                    }
            else:
                return {
                    "response": "I still need some information. " + format_slot_question(missing[0]),
                    "booking_data": booking_data,
                    "is_booking_mode": is_booking_mode,
                    "action": "collecting_info"
                }
        
        # Check for cancellation
        if user_message.lower().strip() in ["no", "cancel", "stop", "nevermind"]:
            return {
                "response": "No problem! I've cancelled the booking process. How else can I help you?",
                "booking_data": {},
                "is_booking_mode": False,
                "action": "booking_cancelled"
            }
        
        # Try to extract slot values from user message
        missing = get_missing_slots(booking_data)
        if missing:
            next_slot = missing[0]
            extracted_value = extract_slot_value(user_message, next_slot, conversation_history)
            
            # If extraction failed for name, try using the whole message as name (common case)
            if not extracted_value and next_slot == "name":
                # If message looks like a name, use it directly
                name_candidate = user_message.strip()
                if 2 <= len(name_candidate) <= 50 and re.match(r"^[A-Za-z\s'-]+$", name_candidate):
                    common_words = ["yes", "no", "ok", "okay", "sure", "thanks", "thank you", "please", "cancel", "stop"]
                    if name_candidate.lower() not in common_words:
                        extracted_value = name_candidate.strip().title()
            
            # If extraction failed for booking_type, try to get it from conversation context or PDF
            if not extracted_value and next_slot == "booking_type":
                # Check if user mentioned a service in recent conversation
                vector_store = load_vector_store()
                if vector_store:
                    # Try to find service names from PDF context
                    try:
                        # Search for service-related content
                        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
                        docs = retriever.get_relevant_documents("tutoring packages sessions classes")
                        service_text = " ".join([doc.page_content for doc in docs])
                        
                        # Check if user message matches any service name from PDF
                        user_lower = user_message.lower()
                        service_keywords = ["single session", "5-session bundle", "10-session bundle", "group session", 
                                          "exam prep", "monthly subscription", "session", "bundle", "package"]
                        
                        for keyword in service_keywords:
                            if keyword in user_lower or keyword in service_text.lower():
                                # Extract the service name
                                if "single session" in user_lower:
                                    extracted_value = "Single Session"
                                elif "5-session" in user_lower or "five session" in user_lower:
                                    extracted_value = "5-Session Bundle"
                                elif "10-session" in user_lower or "ten session" in user_lower:
                                    extracted_value = "10-Session Bundle"
                                elif "group" in user_lower:
                                    extracted_value = "Group Session"
                                elif "exam" in user_lower or "prep" in user_lower:
                                    extracted_value = "Exam Prep Package"
                                elif "monthly" in user_lower or "subscription" in user_lower:
                                    extracted_value = "Monthly Subscription"
                                else:
                                    # Use the message as-is if it looks like a service name
                                    if 2 <= len(user_message.strip()) <= 50:
                                        extracted_value = user_message.strip().title()
                                break
                    except:
                        pass
                
                # If still no value, use the message directly if it's reasonable
                if not extracted_value:
                    message_stripped = user_message.strip()
                    if 2 <= len(message_stripped) <= 50:
                        # Remove common filler words
                        filler_words = ["i", "would", "like", "to", "book", "a", "an", "the", "for", "me", "please", "want"]
                        words = [w for w in message_stripped.split() if w.lower() not in filler_words]
                        if words:
                            extracted_value = " ".join(words).title()
                        else:
                            extracted_value = message_stripped.title()
            
            if extracted_value:
                # Validate the value
                is_valid, error_msg = validate_slot(next_slot, extracted_value)
                if is_valid:
                    booking_data[next_slot] = extracted_value
                    # Check if all slots are filled
                    missing = get_missing_slots(booking_data)
                    if not missing:
                        # All slots filled, ask for confirmation
                        summary = summarize_booking(booking_data)
                        return {
                            "response": summary,
                            "booking_data": booking_data,
                            "is_booking_mode": is_booking_mode,
                            "action": "ready_for_confirmation"
                        }
                    else:
                        # Ask for next slot with more natural language
                        next_question = format_slot_question(missing[0])
                        # Make it more conversational
                        responses = [
                            f"Perfect! {next_question}",
                            f"Great! {next_question}",
                            f"Thanks! {next_question}",
                            f"Got it! {next_question}"
                        ]
                        import random
                        response_text = random.choice(responses)
                        return {
                            "response": response_text,
                            "booking_data": booking_data,
                            "is_booking_mode": is_booking_mode,
                            "action": "collecting_info"
                        }
                else:
                    return {
                        "response": f"❌ {error_msg}\n\n{format_slot_question(next_slot)}",
                        "booking_data": booking_data,
                        "is_booking_mode": is_booking_mode,
                        "action": "validation_error"
                    }
            else:
                # Couldn't extract, ask again with a helpful message
                return {
                    "response": f"I didn't catch that. {format_slot_question(next_slot)}",
                    "booking_data": booking_data,
                    "is_booking_mode": is_booking_mode,
                    "action": "collecting_info"
                }
        else:
            # All slots filled but not confirmed yet
            return {
                "response": summarize_booking(booking_data),
                "booking_data": booking_data,
                "is_booking_mode": is_booking_mode,
                "action": "ready_for_confirmation"
            }
    
    # Not in booking mode - use RAG for general queries or natural conversation
    vector_store = load_vector_store()
    
    # Check if this is a question that might benefit from RAG
    question_keywords = ["what", "when", "where", "how", "why", "tell me", "explain", "information", "about", "services", "pricing", "hours", "policy", "policies", "available", "list", "offer"]
    is_question = any(keyword in user_message.lower() for keyword in question_keywords)
    
    if vector_store and is_question:
        # Use RAG tool for questions - return raw text for faster, direct answers
        try:
            rag_result = rag_tool(user_message, conversation_history, return_raw_text=True)
            if rag_result["status"] == "success":
                response = rag_result["result"]
            else:
                # RAG failed, use LLM
                response = get_llm_response(user_message, conversation_history, False, {})
        except Exception as e:
            # If RAG fails, use LLM
            response = f"I encountered an issue. {get_llm_response(user_message, conversation_history, False, {})}"
    else:
        # General conversation or no vector store - use LLM directly for natural responses
        response = get_llm_response(user_message, conversation_history, False, {})
    
    return {
        "response": response,
        "booking_data": booking_data,
        "is_booking_mode": is_booking_mode,
        "action": "general_query"
    }

def get_llm_response(user_message: str, conversation_history: List[Dict],
                    is_booking_mode: bool, booking_data: Dict) -> str:
    """
    Get response from LLM with enhanced conversational capabilities
    
    Args:
        user_message: User's message
        conversation_history: Conversation history
        is_booking_mode: Whether in booking mode
        booking_data: Current booking data
        
    Returns:
        LLM response string
    """
    try:
        system_prompt = get_system_prompt(is_booking_mode, booking_data)
        messages = []
        
        # Add conversation history (last 15 messages for better context)
        for msg in conversation_history[-15:]:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))
        
        # For Gemini, combine system prompt with first message or add as context
        if not messages:
            # First message - combine system prompt with user message
            combined_message = f"{system_prompt}\n\nUser: {user_message}"
            messages.append(HumanMessage(content=combined_message))
        else:
            # Add system context as first message, then user message
            messages.insert(0, HumanMessage(content=f"System Instructions: {system_prompt}"))
            messages.append(HumanMessage(content=user_message))
        
        # Get response with higher temperature for more natural conversation
        response = llm.invoke(messages)
        return response.content
        
    except Exception as e:
        # More friendly error message
        return f"I'm sorry, I encountered a technical issue: {str(e)}. Could you please try again? I'm here to help!"

