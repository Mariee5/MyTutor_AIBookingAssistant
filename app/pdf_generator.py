"""
PDF generation utilities for creating tutoring session information PDFs
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from typing import Dict
from datetime import datetime


def generate_tutoring_info_pdf(output_path: str, tutoring_data: Dict) -> str:
    """
    Generate professional tutoring session information PDF
    
    Args:
        output_path: Path to save the PDF
        tutoring_data: Dict with courses, batches, pricing, time_slots, days_available, days_off, policies
        
    Returns:
        Path to the generated PDF
    """
    try:
        # Create PDF document
        doc = SimpleDocTemplate(output_path, pagesize=letter,
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=18)
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#FF8C42'),  # Orange
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1a1a1a'),  # Dark
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=11,
            textColor=colors.HexColor('#333333'),
            spaceAfter=12,
            fontName='Helvetica'
        )
        
        # Title
        title = Paragraph("<b>My Tutor</b><br/>Tutoring Session Information", title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.2*inch))
        
        # Introduction
        intro_text = f"""Welcome to My Tutor! This document contains comprehensive information about our tutoring services, 
        including available courses, pricing, schedules, and policies. Generated on {datetime.now().strftime('%B %d, %Y')}."""
        intro = Paragraph(intro_text, body_style)
        elements.append(intro)
        elements.append(Spacer(1, 0.3*inch))
        
        # Course Catalog Section
        elements.append(Paragraph("Course Catalog", heading_style))
        
        courses = tutoring_data.get("courses", [])
        pricing = tutoring_data.get("pricing", {})
        
        if courses:
            course_data = [["Course", "Per Week", "Per Month"]]
            for course in courses:
                course_pricing = pricing.get(course, {})
                per_week = f"${course_pricing.get('per_week', 'N/A')}"
                per_month = f"${course_pricing.get('per_month', 'N/A')}"
                course_data.append([course, per_week, per_month])
            
            course_table = Table(course_data, colWidths=[3*inch, 1.5*inch, 1.5*inch])
            course_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF8C42')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]))
            elements.append(course_table)
            elements.append(Spacer(1, 0.3*inch))
        
        # Batch Information Section
        elements.append(Paragraph("Available Batches", heading_style))
        
        batches = tutoring_data.get("batches", [])
        if batches:
            batch_data = [["Batch Name", "Start Date", "Duration"]]
            for batch in batches:
                batch_data.append([
                    batch.get("name", "N/A"),
                    batch.get("start_date", "N/A"),
                    batch.get("duration", "N/A")
                ])
            
            batch_table = Table(batch_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
            batch_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF8C42')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]))
            elements.append(batch_table)
            elements.append(Spacer(1, 0.3*inch))
        
        # Schedule Information Section
        elements.append(Paragraph("Schedule Information", heading_style))
        
        time_slots = tutoring_data.get("time_slots", [])
        if time_slots:
            schedule_data = [["Time Slot", "Start Time", "End Time"]]
            for slot in time_slots:
                schedule_data.append([
                    slot.get("name", "N/A"),
                    slot.get("start", "N/A"),
                    slot.get("end", "N/A")
                ])
            
            schedule_table = Table(schedule_data, colWidths=[2*inch, 2*inch, 2*inch])
            schedule_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF8C42')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]))
            elements.append(schedule_table)
            elements.append(Spacer(1, 0.2*inch))
        
        # Days Available
        days_available = tutoring_data.get("days_available", [])
        days_off = tutoring_data.get("days_off", [])
        
        days_text = f"<b>Days Available:</b> {', '.join(days_available)}<br/>"
        days_text += f"<b>Days Off:</b> {', '.join(days_off)}"
        elements.append(Paragraph(days_text, body_style))
        elements.append(Spacer(1, 0.3*inch))
        
        # Policies Section
        elements.append(Paragraph("Policies", heading_style))
        
        policies = tutoring_data.get("policies", {})
        
        policy_text = f"""<b>Trial Period:</b> {policies.get('trial_period', 'N/A')}<br/><br/>
        <b>Cancellation Policy:</b> {policies.get('cancellation', 'N/A')}<br/><br/>
        <b>Rescheduling Policy:</b> {policies.get('rescheduling', 'N/A')}"""
        
        elements.append(Paragraph(policy_text, body_style))
        elements.append(Spacer(1, 0.4*inch))
        
        # Footer
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            alignment=TA_CENTER,
            fontName='Helvetica-Oblique'
        )
        
        footer_text = """For more information or to book a session, please contact us through our booking system.<br/>
        <b>My Tutor</b> - Your trusted learning partner"""
        elements.append(Paragraph(footer_text, footer_style))
        
        # Build PDF
        doc.build(elements)
        
        return output_path
        
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        raise e


def generate_sample_tutoring_pdf(output_path: str) -> str:
    """
    Generate a sample tutoring information PDF with default data
    
    Args:
        output_path: Path to save the PDF
        
    Returns:
        Path to the generated PDF
    """
    from app.pdf_extractor import get_default_tutoring_info
    
    default_data = get_default_tutoring_info()
    return generate_tutoring_info_pdf(output_path, default_data)
