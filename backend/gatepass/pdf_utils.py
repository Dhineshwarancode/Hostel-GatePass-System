import io

try:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Image as RLImage
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


def build_gatepass_pdf_bytes(gatepass) -> bytes | None:
    if not REPORTLAB_AVAILABLE:
        return None

    try:
        profile = gatepass.student.student_profile
        student_name = profile.full_name
        department = profile.department
        phone = profile.phone
        year = profile.year
        room = profile.room_number or "N/A"
    except Exception:
        student_name = gatepass.student.username
        department = "N/A"
        phone = "N/A"
        year = "N/A"
        room = "N/A"

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Title'],
        fontSize=20,
        spaceAfter=10,
        textColor=colors.HexColor('#6c63ff'),
        alignment=TA_CENTER,
    )
    header_style = ParagraphStyle(
        'Header',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=6,
        textColor=colors.HexColor('#333333'),
        fontName='Helvetica-Bold',
    )
    footer_style = ParagraphStyle(
        'footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER,
    )

    status_color = {
        'APPROVED': colors.HexColor('#22c55e'),
        'PENDING': colors.HexColor('#f59e0b'),
        'REJECTED': colors.HexColor('#ef4444'),
    }.get(gatepass.status, colors.black)

    story = []
    story.append(Paragraph("Smart Hostel Gatepass", title_style))
    story.append(
        Paragraph(
            "Official Gatepass Document",
            ParagraphStyle(
                'sub',
                parent=styles['Normal'],
                fontSize=11,
                alignment=TA_CENTER,
                textColor=colors.grey,
                spaceAfter=20,
            ),
        )
    )
    story.append(Spacer(1, 0.3 * cm))
    story.append(
        Paragraph(
            f"Status: {gatepass.status}",
            ParagraphStyle(
                'status',
                parent=styles['Normal'],
                fontSize=14,
                fontName='Helvetica-Bold',
                textColor=status_color,
                alignment=TA_CENTER,
                spaceAfter=20,
            ),
        )
    )
    story.append(Spacer(1, 0.3 * cm))

    student_data = [
        ['Gatepass ID', f'GP-{gatepass.id:04d}', 'Date', str(gatepass.date)],
        ['Student Name', student_name, 'Department', department],
        ['Email', gatepass.student.email, 'Year', str(year)],
        ['Phone', phone, 'Room No.', room],
        ['Emergency Contact', gatepass.emergency_contact, '', ''],
    ]
    student_table = Table(student_data, colWidths=[4 * cm, 6 * cm, 4 * cm, 3 * cm])
    student_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f0ff')),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#fafafa')]),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    gp_data = [
        ['Departure Time', str(gatepass.out_time), 'Return Time', str(gatepass.in_time)],
        ['Reason', gatepass.reason, '', ''],
    ]
    if gatepass.remarks:
        gp_data.append(['Remarks', gatepass.remarks, '', ''])
    gp_table = Table(gp_data, colWidths=[4 * cm, 6 * cm, 4 * cm, 3 * cm])
    gp_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
        ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#fafafa')]),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('SPAN', (1, 1), (3, 1)),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    story.append(Paragraph("Student Information", header_style))
    story.append(student_table)
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("Gatepass Details", header_style))
    story.append(gp_table)
    story.append(Spacer(1, 0.5 * cm))

    if gatepass.qr_code and getattr(gatepass.qr_code, 'path', None):
        try:
            story.append(Paragraph("QR Code (for verification at gate)", header_style))
            story.append(RLImage(gatepass.qr_code.path, width=4 * cm, height=4 * cm))
            story.append(Spacer(1, 0.3 * cm))
        except Exception:
            pass

    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("This is a computer-generated document. No signature required.", footer_style))
    story.append(Paragraph(f"Generated on: {gatepass.updated_at.strftime('%d %b %Y %H:%M')}", footer_style))

    doc.build(story)
    return buffer.getvalue()
