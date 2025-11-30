"""
Script to create a test PDF for the booking assistant
"""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

def create_test_pdf():
    """Create a sample service catalog PDF"""
    filename = "service_catalog.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 50, "Beauty Salon - Service Catalog")
    
    # Services Section
    y_position = height - 100
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y_position, "Our Services")
    y_position -= 30
    
    services = [
        ("Haircut", "$30", "Professional haircut with styling consultation"),
        ("Hair Coloring", "$80", "Full hair coloring service with color consultation"),
        ("Hair Styling", "$40", "Professional styling for special occasions"),
        ("Hair Treatment", "$60", "Deep conditioning and repair treatment"),
        ("Manicure", "$25", "Classic manicure with nail shaping and polish"),
        ("Pedicure", "$35", "Relaxing pedicure with foot massage"),
        ("Facial Treatment", "$70", "Deep cleansing facial with mask"),
        ("Massage Therapy", "$60", "60-minute full body massage"),
        ("Waxing", "$30", "Full leg waxing service"),
        ("Makeup Application", "$50", "Professional makeup for events")
    ]
    
    c.setFont("Helvetica", 12)
    for service, price, description in services:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y_position, f"{service} - {price}")
        c.setFont("Helvetica", 10)
        c.drawString(50, y_position - 15, description)
        y_position -= 35
    
    # Operating Hours
    y_position -= 20
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y_position, "Operating Hours")
    y_position -= 25
    
    hours = [
        "Monday - Friday: 9:00 AM - 7:00 PM",
        "Saturday: 10:00 AM - 6:00 PM",
        "Sunday: 11:00 AM - 4:00 PM"
    ]
    
    c.setFont("Helvetica", 12)
    for hour in hours:
        c.drawString(50, y_position, hour)
        y_position -= 20
    
    # Policies Section
    y_position -= 20
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y_position, "Policies")
    y_position -= 25
    
    policies = [
        "Cancellation Policy:",
        "- Cancel 24 hours in advance for full refund",
        "- Cancel less than 24 hours: 50% refund",
        "- No-show: No refund",
        "",
        "Payment:",
        "- We accept cash, credit cards, and digital payments",
        "- Payment is due at the time of service",
        "",
        "Appointments:",
        "- Walk-ins welcome, but appointments recommended",
        "- Please arrive 10 minutes early",
        "- Late arrivals may result in shortened service time"
    ]
    
    c.setFont("Helvetica", 11)
    for policy in policies:
        if policy.startswith("-"):
            c.drawString(60, y_position, policy)
        else:
            c.setFont("Helvetica-Bold", 11)
            c.drawString(50, y_position, policy)
            c.setFont("Helvetica", 11)
        y_position -= 18
    
    # Contact Information
    y_position -= 20
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y_position, "Contact Information")
    y_position -= 25
    
    contact = [
        "Phone: (555) 123-4567",
        "Email: info@beautysalon.com",
        "Address: 123 Main Street, City, State 12345",
        "Website: www.beautysalon.com"
    ]
    
    c.setFont("Helvetica", 12)
    for info in contact:
        c.drawString(50, y_position, info)
        y_position -= 20
    
    # FAQ Section
    y_position -= 20
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y_position, "Frequently Asked Questions")
    y_position -= 25
    
    faqs = [
        ("Q: Do you offer gift certificates?", "A: Yes! Gift certificates are available for any amount and make perfect gifts."),
        ("Q: How long does a haircut take?", "A: A standard haircut typically takes 30-45 minutes."),
        ("Q: Do you use organic products?", "A: We offer both organic and traditional product options. Please ask your stylist."),
        ("Q: Can I bring my child?", "A: Children are welcome! We offer special pricing for children's services."),
        ("Q: What if I'm not satisfied?", "A: We guarantee our work. If you're not happy, we'll fix it at no charge.")
    ]
    
    c.setFont("Helvetica", 11)
    for q, a in faqs:
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y_position, q)
        y_position -= 18
        c.setFont("Helvetica", 10)
        c.drawString(50, y_position, a)
        y_position -= 25
    
    c.save()
    print(f"Created {filename}")
    return filename

if __name__ == "__main__":
    create_test_pdf()

