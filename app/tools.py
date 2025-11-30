"""
Tool functions for RAG, Booking, and Email
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Optional
from app.config import (
    SMTP_SERVER, SMTP_PORT, SMTP_EMAIL, SMTP_PASSWORD,
    SENDGRID_API_KEY, SENDGRID_FROM_EMAIL, SENDGRID_FROM_NAME
)
from app.rag_pipeline import get_rag_response, load_vector_store
from db.database import (
    create_customer, get_customer_by_email, create_booking, 
    get_booking_by_id
)

def rag_tool(query: str, conversation_history: list, return_raw_text: bool = False) -> Dict[str, str]:
    """
    RAG Tool: Retrieves information from uploaded PDFs
    
    Args:
        query: User's question
        conversation_history: Recent conversation messages
        return_raw_text: If True, return raw extracted text (faster for service listings)
        
    Returns:
        Dict with 'result' (answer) and 'status' (success/error)
    """
    try:
        vector_store = load_vector_store()
        # For service-related queries, return raw text for faster response
        query_lower = query.lower()
        if any(keyword in query_lower for keyword in ["services", "available", "what are", "list", "offer"]):
            return_raw_text = True
        
        response = get_rag_response(query, conversation_history, vector_store, return_raw_text=return_raw_text)
        return {
            "result": response,
            "status": "success"
        }
    except Exception as e:
        return {
            "result": f"Error retrieving information: {str(e)}. Please make sure PDFs are uploaded.",
            "status": "error"
        }

def booking_persistence_tool(booking_data: Dict) -> Dict[str, any]:
    """
    Booking Persistence Tool: Saves booking to database
    
    Args:
        booking_data: Dict with name, email, phone, booking_type, date, time
        
    Returns:
        Dict with 'success', 'booking_id', and 'message'
    """
    try:
        # Validate required fields
        # Check for required fields (support both legacy and enhanced)
        has_enhanced = 'start_date' in booking_data and 'duration' in booking_data
        has_legacy = 'date' in booking_data and 'time' in booking_data
        
        if has_enhanced:
            required_fields = ["name", "email", "phone", "booking_type", "start_date", "duration", "time_range"]
        elif has_legacy:
            required_fields = ["name", "email", "phone", "booking_type", "date", "time"]
        else:
            return {
                "success": False,
                "booking_id": None,
                "message": "Missing required booking fields"
            }
        
        for field in required_fields:
            if field not in booking_data or not booking_data[field]:
                # Skip validation for time_range if we have start_time and end_time
                if field == "time_range" and ('start_time' in booking_data and 'end_time' in booking_data):
                    continue
                return {
                    "success": False,
                    "booking_id": None,
                    "message": f"Missing required field: {field}"
                }
        
        # Check if customer exists, otherwise create
        customer = get_customer_by_email(booking_data["email"])
        if customer:
            customer_id = customer["customer_id"]
        else:
            customer_id = create_customer(
                booking_data["name"],
                booking_data["email"],
                booking_data["phone"]
            )
        
        # Create booking with appropriate fields
        if has_enhanced:
            booking_id = create_booking(
                customer_id=customer_id,
                booking_type=booking_data["booking_type"],
                start_date=booking_data.get("start_date", ""),
                end_date=booking_data.get("end_date", ""),
                duration=booking_data.get("duration", ""),
                start_time=booking_data.get("start_time", ""),
                end_time=booking_data.get("end_time", ""),
                status="confirmed"
            )
        else:
            booking_id = create_booking(
                customer_id=customer_id,
                booking_type=booking_data["booking_type"],
                date=booking_data["date"],
                time=booking_data["time"],
                status="confirmed"
            )
        
        return {
            "success": True,
            "booking_id": booking_id,
            "message": f"Booking created successfully with ID: {booking_id}"
        }
        
    except Exception as e:
        return {
            "success": False,
            "booking_id": None,
            "message": f"Error saving booking: {str(e)}"
        }

def send_email_via_sendgrid(to_email: str, subject: str, html_content: str, text_content: str = "") -> Dict[str, any]:
    """
    Send email using SendGrid API
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        html_content: HTML email content
        text_content: Plain text fallback content
        
    Returns:
        Dict with 'success' and 'message'
    """
    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail, Email, To, Content
        
        message = Mail(
            from_email=Email(SENDGRID_FROM_EMAIL, SENDGRID_FROM_NAME),
            to_emails=To(to_email),
            subject=subject,
            html_content=Content("text/html", html_content)
        )
        
        if text_content:
            message.plain_text_content = Content("text/plain", text_content)
        
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        
        if response.status_code in [200, 201, 202]:
            return {
                "success": True,
                "message": "Email sent successfully via SendGrid"
            }
        else:
            return {
                "success": False,
                "message": f"SendGrid returned status code: {response.status_code}"
            }
            
    except Exception as e:
        return {
            "success": False,
            "message": f"SendGrid error: {str(e)}"
        }

def send_email_via_smtp(to_email: str, subject: str, body: str) -> Dict[str, any]:
    """
    Send email using SMTP (fallback method)
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Email body content
        
    Returns:
        Dict with 'success' and 'message'
    """
    try:
        # Create email
        msg = MIMEMultipart()
        msg["From"] = SMTP_EMAIL
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        
        # Send email
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        return {
            "success": True,
            "message": "Email sent successfully via SMTP"
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"SMTP error: {str(e)}"
        }

def email_tool(to_email: str, subject: str, body: str, html_content: str = "") -> Dict[str, any]:
    """
    Email Tool: Sends email confirmation (tries SendGrid first, falls back to SMTP)
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Plain text email body content
        html_content: Optional HTML email content
        
    Returns:
        Dict with 'success' and 'message'
    """
    try:
        # Validate email
        if not to_email or "@" not in to_email:
            return {
                "success": False,
                "message": "Invalid email address"
            }
        
        # Try SendGrid first if configured
        if SENDGRID_API_KEY and SENDGRID_FROM_EMAIL:
            result = send_email_via_sendgrid(to_email, subject, html_content or body, body)
            if result["success"]:
                return result
            # If SendGrid fails, try SMTP fallback
        
        # Try SMTP if configured
        if SMTP_EMAIL and SMTP_PASSWORD:
            return send_email_via_smtp(to_email, subject, body)
        
        # If no email service is configured
        return {
            "success": True,
            "message": "Email service not configured. In production, email would be sent."
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"Error sending email: {str(e)}"
        }

def create_booking_email_html(customer_name: str, booking_id: int, booking_type: str, 
                              date: str, time: str) -> str:
    """
    Create professional HTML email template for booking confirmation
    
    Args:
        customer_name: Customer's name
        booking_id: Booking ID
        booking_type: Type of booking/service
        date: Booking date
        time: Booking time
        
    Returns:
        HTML email content
    """
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{
                font-family: 'Roboto', 'Arial', sans-serif;
                line-height: 1.6;
                color: #333333;
                background-color: #f4f4f4;
                margin: 0;
                padding: 0;
            }}
            .email-container {{
                max-width: 600px;
                margin: 20px auto;
                background-color: #ffffff;
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }}
            .header {{
                background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
                padding: 30px 20px;
                text-align: center;
            }}
            .header h1 {{
                margin: 0;
                font-size: 32px;
                font-weight: bold;
            }}
            .header .my {{
                color: #ffffff;
            }}
            .header .tutor {{
                color: #FF8C42;
            }}
            .content {{
                padding: 30px 20px;
            }}
            .greeting {{
                font-size: 18px;
                color: #333333;
                margin-bottom: 20px;
            }}
            .message {{
                font-size: 16px;
                color: #555555;
                margin-bottom: 25px;
            }}
            .booking-details {{
                background-color: #f9f9f9;
                border-left: 4px solid #FF8C42;
                padding: 20px;
                margin: 25px 0;
                border-radius: 4px;
            }}
            .booking-details h2 {{
                margin-top: 0;
                color: #1a1a1a;
                font-size: 20px;
                margin-bottom: 15px;
            }}
            .detail-row {{
                display: flex;
                padding: 8px 0;
                border-bottom: 1px solid #e0e0e0;
            }}
            .detail-row:last-child {{
                border-bottom: none;
            }}
            .detail-label {{
                font-weight: bold;
                color: #333333;
                min-width: 140px;
            }}
            .detail-value {{
                color: #555555;
            }}
            .status-badge {{
                display: inline-block;
                background-color: #4CAF50;
                color: white;
                padding: 6px 12px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 14px;
            }}
            .footer {{
                background-color: #f9f9f9;
                padding: 20px;
                text-align: center;
                font-size: 14px;
                color: #777777;
                border-top: 1px solid #e0e0e0;
            }}
            .footer p {{
                margin: 5px 0;
            }}
            .cta-button {{
                display: inline-block;
                background-color: #FF8C42;
                color: white;
                padding: 12px 30px;
                text-decoration: none;
                border-radius: 5px;
                margin: 20px 0;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <div class="email-container">
            <div class="header">
                <h1><span class="my">My</span> <span class="tutor">Tutor</span></h1>
            </div>
            
            <div class="content">
                <p class="greeting">Dear {customer_name},</p>
                
                <p class="message">
                    Thank you for booking with My Tutor! We're excited to confirm your upcoming session.
                </p>
                
                <div class="booking-details">
                    <h2>Booking Confirmation</h2>
                    <div class="detail-row">
                        <span class="detail-label">Booking ID:</span>
                        <span class="detail-value">#{booking_id}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Service:</span>
                        <span class="detail-value">{booking_type}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Date:</span>
                        <span class="detail-value">{date}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Time:</span>
                        <span class="detail-value">{time}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Status:</span>
                        <span class="detail-value"><span class="status-badge">CONFIRMED</span></span>
                    </div>
                </div>
                
                <p class="message">
                    Please arrive 5 minutes early for your session. If you need to reschedule or have any questions, 
                    please don't hesitate to contact us.
                </p>
                
                <p class="message">
                    We look forward to helping you achieve your learning goals!
                </p>
            </div>
            
            <div class="footer">
                <p><strong>My Tutor</strong></p>
                <p>Your trusted learning partner</p>
                <p style="margin-top: 15px; font-size: 12px;">
                    This is an automated confirmation email. Please do not reply to this message.
                </p>
            </div>
        </div>
    </body>
    </html>
    """
    return html

def send_booking_confirmation_email(booking_id: int, customer_email: str, 
                                   customer_name: str, booking_type: str, 
                                   date: str, time: str) -> Dict[str, any]:
    """
    Helper function to send booking confirmation email
    
    Args:
        booking_id: Booking ID
        customer_email: Customer email
        customer_name: Customer name
        booking_type: Type of booking
        date: Booking date
        time: Booking time
        
    Returns:
        Result from email_tool
    """
    subject = f"Booking Confirmation - My Tutor (ID: {booking_id})"
    
    # Create HTML email
    html_content = create_booking_email_html(
        customer_name, booking_id, booking_type, date, time
    )
    
    # Create plain text fallback
    text_content = f"""
Dear {customer_name},

Thank you for booking with My Tutor!

BOOKING CONFIRMATION
--------------------
Booking ID: #{booking_id}
Service: {booking_type}
Date: {date}
Time: {time}
Status: CONFIRMED

Please arrive 5 minutes early for your session. If you need to reschedule or have any questions, please don't hesitate to contact us.

We look forward to helping you achieve your learning goals!

Best regards,
My Tutor Team

---
This is an automated confirmation email.
"""
    
    return email_tool(customer_email, subject, text_content, html_content)

