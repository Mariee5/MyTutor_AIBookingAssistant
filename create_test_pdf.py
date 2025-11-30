"""
Script to create a test PDF for the booking assistant
"""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

def create_test_pdf():
    """Create a sample service catalog PDF"""
    filename = "test_service_catalog.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 50, "Beauty Salon & Spa - Service Catalog")
    
    # Services Section
    y_position = height - 100
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y_position, "Our Services")
    y_position -= 30
    
    services = [
        ("Haircut & Styling", "$30 - $50", "Professional haircuts for men and women. Includes wash, cut, and style."),
        ("Hair Coloring", "$80 - $150", "Full color, highlights, and balayage. Consultation included."),
        ("Hair Treatment", "$40 - $80", "Deep conditioning, keratin treatment, and hair spa."),
        ("Facial Treatment", "$60 - $120", "Deep cleansing, anti-aging, and hydrating facials."),
        ("Massage Therapy", "$70 - $120", "Swedish, deep tissue, and hot stone massage. 60-90 minutes."),
        ("Manicure & Pedicure", "$35 - $65", "Classic and gel manicures. Spa pedicures with foot massage."),
        ("Waxing Services", "$25 - $80", "Full body waxing services. Brazilian, bikini, and facial waxing."),
        ("Bridal Packages", "$200 - $500", "Complete bridal makeover including hair, makeup, and styling.")
    ]
    
    c.setFont("Helvetica", 12)
    for service, price, description in services:
        if y_position < 100:
            c.showPage()
            y_position = height - 50
        
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_position, f"• {service} - {price}")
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
    
    # New Page - Policies
    c.showPage()
    y_position = height - 50
    
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, y_position, "Policies & Information")
    y_position -= 40
    
    policies = [
        ("Operating Hours", "Monday - Friday: 9:00 AM - 7:00 PM\nSaturday: 10:00 AM - 6:00 PM\nSunday: 11:00 AM - 5:00 PM"),
        ("Cancellation Policy", "Cancellations must be made at least 24 hours in advance for a full refund.\nCancellations made less than 24 hours before appointment: 50% refund.\nNo-show appointments: No refund."),
        ("Booking Policy", "Appointments can be booked online, by phone, or in person.\nWalk-ins are welcome but subject to availability.\nWe recommend booking in advance for weekends and holidays."),
        ("Payment Methods", "We accept cash, credit cards, debit cards, and digital payments.\nA deposit may be required for services over $100."),
        ("Contact Information", "Phone: (555) 123-4567\nEmail: info@beautysalon.com\nAddress: 123 Main Street, City, State 12345")
    ]
    
    c.setFont("Helvetica", 12)
    for title, content in policies:
        if y_position < 150:
            c.showPage()
            y_position = height - 50
        
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_position, title)
        y_position -= 20
        
        c.setFont("Helvetica", 11)
        for line in content.split('\n'):
            c.drawString(70, y_position, line)
            y_position -= 15
        y_position -= 15
    
    # New Page - FAQs
    c.showPage()
    y_position = height - 50
    
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, y_position, "Frequently Asked Questions")
    y_position -= 40
    
    faqs = [
        ("How far in advance should I book?", "We recommend booking at least 1-2 weeks in advance, especially for weekends and popular services like hair coloring and bridal packages."),
        ("Do you offer gift certificates?", "Yes! Gift certificates are available for any amount and can be purchased in-store or online. They never expire."),
        ("What should I bring to my appointment?", "Just bring yourself! We provide all necessary products and tools. If you have specific product preferences, feel free to bring them."),
        ("Do you offer group bookings?", "Yes, we can accommodate group bookings for special events. Please call us at least 2 weeks in advance to arrange group services."),
        ("Is parking available?", "Yes, we have free parking available for all customers in our parking lot behind the building."),
        ("What is your refund policy?", "Services are non-refundable once completed. However, if you're not satisfied, please contact us within 48 hours and we'll work with you to make it right.")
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
    print(f"Created test PDF: {filename}")

if __name__ == "__main__":
    create_test_pdf()

