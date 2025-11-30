"""
Script to create a tutoring services PDF for the booking assistant
"""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

def create_tutoring_pdf():
    """Create a tutoring services catalog PDF"""
    filename = "tutoring_services_catalog.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 50, "MyTutor - Tutoring Services Catalog")
    
    # Services Section
    y_position = height - 100
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y_position, "Available Tutoring Services")
    y_position -= 30
    
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y_position, "Tutoring Packages:")
    y_position -= 25
    
    packages = [
        ("Single Session", "$40/hour", "One-on-one tutoring session for any subject. Perfect for quick help or test preparation."),
        ("5-Session Bundle", "$180 ($36/hour)", "Save $20 when you book 5 sessions. Ideal for regular weekly tutoring."),
        ("10-Session Bundle", "$320 ($32/hour)", "Best value! Save $80 when you book 10 sessions. Perfect for long-term support."),
        ("Group Session (2-4 students)", "$25/student/hour", "Learn with peers! Group sessions are great for collaborative learning."),
        ("Exam Prep Package", "$200", "Comprehensive 6-hour exam preparation package with practice tests and review materials."),
        ("Monthly Subscription", "$300/month", "Unlimited sessions per month (up to 20 hours). Best for intensive study periods.")
    ]
    
    c.setFont("Helvetica", 12)
    for package, price, description in packages:
        if y_position < 100:
            c.showPage()
            y_position = height - 50
        
        c.setFont("Helvetica-Bold", 13)
        c.drawString(50, y_position, f"• {package} - {price}")
        y_position -= 20
        
        c.setFont("Helvetica", 11)
        text_lines = description.split()
        line = ""
        for word in text_lines:
            if c.stringWidth(line + word, "Helvetica", 11) < width - 100:
                line += word + " "
            else:
                c.drawString(70, y_position, line)
                y_position -= 15
                line = word + " "
        if line:
            c.drawString(70, y_position, line)
        y_position -= 25
    
    # New Page - Subjects
    c.showPage()
    y_position = height - 50
    
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y_position, "Subjects We Offer")
    y_position -= 30
    
    subjects = [
        ("Mathematics", "Algebra, Geometry, Calculus, Statistics, Pre-Calculus"),
        ("Science", "Physics, Chemistry, Biology, Environmental Science"),
        ("English & Literature", "Reading Comprehension, Essay Writing, Grammar, Literature Analysis"),
        ("Languages", "Spanish, French, German, Mandarin, ESL"),
        ("Social Studies", "History, Geography, Civics, Economics"),
        ("Computer Science", "Programming (Python, Java, C++), Web Development, Data Structures"),
        ("Test Preparation", "SAT, ACT, GRE, GMAT, AP Exams, IB Exams"),
        ("Elementary Subjects", "All core subjects for grades K-5")
    ]
    
    c.setFont("Helvetica", 12)
    for subject, details in subjects:
        if y_position < 100:
            c.showPage()
            y_position = height - 50
        
        c.setFont("Helvetica-Bold", 13)
        c.drawString(50, y_position, f"• {subject}")
        y_position -= 20
        
        c.setFont("Helvetica", 11)
        c.drawString(70, y_position, details)
        y_position -= 30
    
    # New Page - Available Hours
    c.showPage()
    y_position = height - 50
    
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y_position, "Available Tutoring Hours")
    y_position -= 30
    
    c.setFont("Helvetica", 12)
    hours_text = """Our tutors are available during the following slots:

Day          Morning Slots        Afternoon Slots      Evening Slots
Monday - Friday    9:00 AM - 11:00 AM    2:00 PM - 4:00 PM      6:00 PM - 8:00 PM
Saturday           10:00 AM - 1:00 PM    Not Available         5:00 PM - 7:00 PM
Sunday             Closed                Closed                 Closed

Note: Weekend slots fill up quickly. We recommend booking in advance."""
    
    for line in hours_text.split('\n'):
        if y_position < 100:
            c.showPage()
            y_position = height - 50
        c.drawString(50, y_position, line)
        y_position -= 18
    
    # New Page - Policies
    c.showPage()
    y_position = height - 50
    
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y_position, "Policies & Information")
    y_position -= 30
    
    policies = [
        ("Cancellation Policy", "Cancellations must be made at least 24 hours in advance for a full refund.\nCancellations made less than 24 hours before session: 50% refund.\nNo-show sessions: No refund. Rescheduling is allowed with 12-hour notice."),
        ("Booking Policy", "Sessions can be booked online, by phone, or email.\nWe recommend booking at least 2-3 days in advance for preferred time slots.\nSame-day bookings are subject to tutor availability."),
        ("Payment Methods", "We accept credit cards, debit cards, PayPal, and bank transfers.\nPayment is required at the time of booking.\nBundles and subscriptions are non-refundable but transferable."),
        ("Session Format", "Sessions can be conducted:\n- In-person at our learning center\n- Online via video call (Zoom, Google Meet)\n- Hybrid (mix of both)\nAll online sessions include shared whiteboard and screen sharing."),
        ("What to Bring", "For in-person sessions: Bring your textbooks, notes, and any specific questions.\nFor online sessions: Ensure stable internet connection and a quiet space.\nWe provide all digital materials and resources.")
    ]
    
    c.setFont("Helvetica", 12)
    for title, content in policies:
        if y_position < 150:
            c.showPage()
            y_position = height - 50
        
        c.setFont("Helvetica-Bold", 13)
        c.drawString(50, y_position, title)
        y_position -= 20
        
        c.setFont("Helvetica", 11)
        for line in content.split('\n'):
            c.drawString(70, y_position, line)
            y_position -= 15
        y_position -= 10
    
    # New Page - Contact & FAQs
    c.showPage()
    y_position = height - 50
    
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y_position, "Contact Information")
    y_position -= 30
    
    contact_info = [
        "Email: support@mytutor.com",
        "Phone: +1 (555) 123-4567",
        "Address: 123 Education Street, Learning City, LC 12345",
        "Website: www.mytutor.com",
        "Office Hours: Monday-Friday 9 AM - 6 PM"
    ]
    
    c.setFont("Helvetica", 12)
    for info in contact_info:
        c.drawString(70, y_position, info)
        y_position -= 20
    
    y_position -= 20
    
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y_position, "Frequently Asked Questions")
    y_position -= 30
    
    faqs = [
        ("How do I choose the right tutor?", "All our tutors are qualified and experienced. You can request a specific tutor or let us match you based on your subject and learning style. We offer a free 15-minute consultation to ensure a good fit."),
        ("Can I change tutors if it's not working?", "Absolutely! We want you to have the best learning experience. You can request a tutor change at any time, and we'll match you with another qualified tutor."),
        ("What if I need to reschedule a session?", "You can reschedule any session with at least 12 hours notice through our online portal or by calling us. Same-day rescheduling may incur a small fee."),
        ("Do you offer group tutoring?", "Yes! Group sessions (2-4 students) are available for $25 per student per hour. Great for study groups or siblings learning the same subject."),
        ("Are online sessions as effective as in-person?", "Yes! Our online platform includes interactive whiteboards, screen sharing, and real-time collaboration tools. Many students prefer online sessions for their convenience."),
        ("What age groups do you tutor?", "We tutor students from elementary school (grade 1) through college and adult learners. We have specialized tutors for each age group and learning level.")
    ]
    
    c.setFont("Helvetica", 12)
    for question, answer in faqs:
        if y_position < 150:
            c.showPage()
            y_position = height - 50
        
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y_position, f"Q: {question}")
        y_position -= 20
        
        c.setFont("Helvetica", 11)
        text_lines = answer.split()
        line = ""
        for word in text_lines:
            if c.stringWidth(line + word, "Helvetica", 11) < width - 100:
                line += word + " "
            else:
                c.drawString(70, y_position, line)
                y_position -= 15
                line = word + " "
        if line:
            c.drawString(70, y_position, line)
        y_position -= 25
    
    c.save()
    print(f"Created tutoring PDF: {filename}")

if __name__ == "__main__":
    create_tutoring_pdf()

