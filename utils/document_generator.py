from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import io

def generate_pdf(resume_data):
    """
    Generate a PDF resume from structured data

    Args:
        resume_data: Dictionary with resume information

    Returns:
        BytesIO buffer containing the PDF
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                          rightMargin=0.75*inch, leftMargin=0.75*inch,
                          topMargin=0.75*inch, bottomMargin=0.75*inch)

    # Container for the 'Flowable' objects
    elements = []

    # Define styles
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='#2C3E50',
        spaceAfter=6,
        alignment=TA_CENTER
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#34495E',
        spaceAfter=6,
        spaceBefore=12
    )

    normal_style = styles['Normal']

    # Add name
    name = Paragraph(resume_data.get('name', 'Your Name'), title_style)
    elements.append(name)
    elements.append(Spacer(1, 0.1*inch))

    # Add contact info
    contact = resume_data.get('contact', {})
    contact_text = f"{contact.get('email', '')} | {contact.get('phone', '')} | {contact.get('location', '')}"
    if contact.get('linkedin'):
        contact_text += f" | {contact.get('linkedin')}"

    contact_para = Paragraph(contact_text, normal_style)
    elements.append(contact_para)
    elements.append(Spacer(1, 0.2*inch))

    # Add summary
    if resume_data.get('summary'):
        elements.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
        elements.append(Paragraph(resume_data['summary'], normal_style))
        elements.append(Spacer(1, 0.1*inch))

    # Add experience
    if resume_data.get('experience'):
        elements.append(Paragraph("EXPERIENCE", heading_style))
        for exp in resume_data['experience']:
            exp_title = Paragraph(f"<b>{exp.get('title', '')}</b> - {exp.get('company', '')}", normal_style)
            elements.append(exp_title)
            exp_details = Paragraph(f"{exp.get('location', '')} | {exp.get('dates', '')}", normal_style)
            elements.append(exp_details)

            for achievement in exp.get('achievements', []):
                achievement_para = Paragraph(f"• {achievement}", normal_style)
                elements.append(achievement_para)

            elements.append(Spacer(1, 0.1*inch))

    # Add education
    if resume_data.get('education'):
        elements.append(Paragraph("EDUCATION", heading_style))
        for edu in resume_data['education']:
            edu_para = Paragraph(
                f"<b>{edu.get('degree', '')}</b> - {edu.get('institution', '')}, {edu.get('location', '')} | {edu.get('graduation', '')}",
                normal_style
            )
            elements.append(edu_para)
            if edu.get('details'):
                elements.append(Paragraph(edu['details'], normal_style))
            elements.append(Spacer(1, 0.1*inch))

    # Add skills
    if resume_data.get('skills'):
        elements.append(Paragraph("SKILLS", heading_style))
        skills = resume_data['skills']

        if skills.get('technical'):
            tech_skills = ", ".join(skills['technical'])
            elements.append(Paragraph(f"<b>Technical:</b> {tech_skills}", normal_style))

        if skills.get('soft'):
            soft_skills = ", ".join(skills['soft'])
            elements.append(Paragraph(f"<b>Soft Skills:</b> {soft_skills}", normal_style))

        elements.append(Spacer(1, 0.1*inch))

    # Add certifications
    if resume_data.get('certifications'):
        elements.append(Paragraph("CERTIFICATIONS", heading_style))
        for cert in resume_data['certifications']:
            elements.append(Paragraph(f"• {cert}", normal_style))
        elements.append(Spacer(1, 0.1*inch))

    # Add projects
    if resume_data.get('projects'):
        elements.append(Paragraph("PROJECTS", heading_style))
        for project in resume_data['projects']:
            proj_title = Paragraph(f"<b>{project.get('name', '')}</b>", normal_style)
            elements.append(proj_title)
            elements.append(Paragraph(project.get('description', ''), normal_style))
            if project.get('technologies'):
                tech_list = ", ".join(project['technologies'])
                elements.append(Paragraph(f"Technologies: {tech_list}", normal_style))
            elements.append(Spacer(1, 0.1*inch))

    # Build PDF
    doc.build(elements)
    buffer.seek(0)

    return buffer


def generate_docx(resume_data):
    """
    Generate a DOCX resume from structured data

    Args:
        resume_data: Dictionary with resume information

    Returns:
        BytesIO buffer containing the DOCX
    """
    doc = Document()

    # Set document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    # Add name
    name_para = doc.add_paragraph(resume_data.get('name', 'Your Name'))
    name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_para.runs[0].font.size = Pt(24)
    name_para.runs[0].font.bold = True
    name_para.runs[0].font.color.rgb = RGBColor(44, 62, 80)

    # Add contact info
    contact = resume_data.get('contact', {})
    contact_text = f"{contact.get('email', '')} | {contact.get('phone', '')} | {contact.get('location', '')}"
    if contact.get('linkedin'):
        contact_text += f"\n{contact.get('linkedin')}"

    contact_para = doc.add_paragraph(contact_text)
    contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    contact_para.runs[0].font.size = Pt(10)

    doc.add_paragraph()  # Spacer

    # Add summary
    if resume_data.get('summary'):
        doc.add_heading('PROFESSIONAL SUMMARY', level=2)
        doc.add_paragraph(resume_data['summary'])

    # Add experience
    if resume_data.get('experience'):
        doc.add_heading('EXPERIENCE', level=2)
        for exp in resume_data['experience']:
            exp_para = doc.add_paragraph()
            exp_para.add_run(f"{exp.get('title', '')} - {exp.get('company', '')}").bold = True

            details_para = doc.add_paragraph(f"{exp.get('location', '')} | {exp.get('dates', '')}")
            details_para.runs[0].font.italic = True

            for achievement in exp.get('achievements', []):
                doc.add_paragraph(achievement, style='List Bullet')

    # Add education
    if resume_data.get('education'):
        doc.add_heading('EDUCATION', level=2)
        for edu in resume_data['education']:
            edu_para = doc.add_paragraph()
            edu_para.add_run(edu.get('degree', '')).bold = True
            edu_para.add_run(f" - {edu.get('institution', '')}, {edu.get('location', '')} | {edu.get('graduation', '')}")

            if edu.get('details'):
                doc.add_paragraph(edu['details'])

    # Add skills
    if resume_data.get('skills'):
        doc.add_heading('SKILLS', level=2)
        skills = resume_data['skills']

        if skills.get('technical'):
            tech_para = doc.add_paragraph()
            tech_para.add_run('Technical: ').bold = True
            tech_para.add_run(", ".join(skills['technical']))

        if skills.get('soft'):
            soft_para = doc.add_paragraph()
            soft_para.add_run('Soft Skills: ').bold = True
            soft_para.add_run(", ".join(skills['soft']))

    # Add certifications
    if resume_data.get('certifications'):
        doc.add_heading('CERTIFICATIONS', level=2)
        for cert in resume_data['certifications']:
            doc.add_paragraph(cert, style='List Bullet')

    # Add projects
    if resume_data.get('projects'):
        doc.add_heading('PROJECTS', level=2)
        for project in resume_data['projects']:
            proj_para = doc.add_paragraph()
            proj_para.add_run(project.get('name', '')).bold = True
            doc.add_paragraph(project.get('description', ''))

            if project.get('technologies'):
                tech_text = "Technologies: " + ", ".join(project['technologies'])
                doc.add_paragraph(tech_text)

    # Save to buffer
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    return buffer
