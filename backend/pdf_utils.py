from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
from xml.sax.saxutils import escape


def create_pdf(title, content):
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=0.75*inch, leftMargin=0.75*inch, topMargin=0.75*inch, bottomMargin=0.75*inch)
    styles = getSampleStyleSheet()
    story = [Paragraph(escape(title), styles["Title"]), Spacer(1, 0.25*inch)]
    for paragraph in content.split("\n"):
        if paragraph.strip():
            story.append(Paragraph(escape(paragraph.strip()), styles["BodyText"]))
            story.append(Spacer(1, 0.12*inch))
    document.build(story)
    buffer.seek(0)
    return buffer
