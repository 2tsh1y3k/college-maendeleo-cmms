import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from django.core.files.base import ContentFile
from django.conf import settings

def generate_receipt_pdf(payment, logo_path=None):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # === HEADER ===
    if logo_path:
        p.drawImage(logo_path, 2*cm, height - 4*cm, width=3*cm, preserveAspectRatio=True, mask="auto")

    # School name at center
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(width/2, height - 2*cm, "Collège Maendeleo")

    # School address/contact at top right
    p.setFont("Helvetica", 10)
    p.drawRightString(width - 2*cm, height - 2.5*cm, "Durba, Haut-Uélé, RDC")
    p.drawRightString(width - 2*cm, height - 3.2*cm, "Tel: +243 97 000 0000")

    # Receipt title
    p.setFont("Helvetica-Bold", 14)
    p.drawCentredString(width/2, height - 4.5*cm, "REÇU DE PAIEMENT")

    y = height - 6*cm

    # === STUDENT INFO ===
    student = payment.student
    p.setFont("Helvetica-Bold", 11)
    p.drawString(2*cm, y, f"Élève : {student.full_name} (ID: {student.student_id})")
    y -= 0.7*cm
    p.setFont("Helvetica", 10)
    p.drawString(2*cm, y, f"Année académique : {payment.academic_year}")
    y -= 0.7*cm
    if student.classroom:
        p.drawString(2*cm, y, f"Classe : {student.classroom} | Option : {getattr(student, 'option', '-')}")
        y -= 0.7*cm

    # === PAYMENT INFO ===
    p.setFont("Helvetica-Bold", 11)
    p.drawString(2*cm, y, "Informations de paiement :")
    y -= 0.5*cm

    p.setFont("Helvetica", 10)
    p.drawString(2.5*cm, y, f"Type de frais : {payment.fee_type}")
    y -= 0.6*cm
    p.drawString(2.5*cm, y, f"Méthode : {payment.payment_method}")
    y -= 0.6*cm
    p.drawString(2.5*cm, y, f"Montant payé : {payment.amount} CDF")
    y -= 0.6*cm
    p.drawString(2.5*cm, y, f"Date/Heure : {payment.date.strftime('%d-%m-%Y %H:%M')}")
    y -= 0.6*cm
    p.drawString(2.5*cm, y, f"Référence : {payment.receipt_number}")
    y -= 0.6*cm
    p.drawString(2.5*cm, y, f"Statut : {payment.status}")
    y -= 1*cm

    # === STAFF ===
    p.setFont("Helvetica-Bold", 11)
    p.drawString(2*cm, y, "Enregistré par :")
    y -= 0.6*cm
    p.setFont("Helvetica", 10)
    if payment.recorded_by:
        p.drawString(2.5*cm, y, f"Nom : {payment.recorded_by.get_full_name()} (ID: {payment.recorded_by.id})")
    else:
        p.drawString(2.5*cm, y, "Nom : N/A")

    y -= 1.5*cm

    # === SIGNATURE ===
    p.line(2*cm, y, 8*cm, y)
    p.drawString(2*cm, y - 0.5*cm, "Signature du personnel")

    # === FOOTER ===
    p.setFont("Helvetica-Oblique", 9)
    p.drawCentredString(width/2, 2*cm, "Merci pour votre paiement !")
    p.drawCentredString(width/2, 1.3*cm, "Pour toute question, contactez le bureau de l’école.")

    p.showPage()
    p.save()

    buffer.seek(0)
    return buffer
