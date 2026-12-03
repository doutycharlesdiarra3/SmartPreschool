from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def generer_attestations(queryset):
    buffer = BytesIO()  # Crée un espace temporaire en mémoire pour modifier un fichier sans l'enregistrer physiquement sur le disque
    pdf = canvas.Canvas(buffer, pagesize=A4)    # Crée notre document PDF dans cet espace

    largeur, hauteur = A4

    # Select_related optimise les requêtes en récupérant les objets liés via des relations de type ForeignKey ou OneToOne.
    for inscription in queryset.select_related(
        "eleve",
        "classe",
        "classe__annee_scolaire",
    ):
        eleve = inscription.eleve
        classe = inscription.classe

        annee = classe.annee_scolaire

        pdf.setFont("Helvetica-Bold", 18)
        pdf.drawCentredString(
            largeur / 2,
            hauteur - 100,
            "ATTESTATION D'INSCRIPTION",
        )
        
        pdf.setFont("Helvetica", 12)
        pdf.drawString(65, hauteur - 180, "Je soussigné(e), Directeur(trice) de l'établissement (La-Primaire), atteste que l'élève :")
        
        texte = pdf.beginText(65, hauteur - 210)
        texte.setFont("Helvetica-Bold", 14)
        texte.textOut(f"{eleve.nom} {eleve.prenom} ")
        
        texte.setFont("Helvetica", 12)
        texte.textOut(f"est inscrit(e) dans la classe : ")
        
        texte.setFont("Helvetica-Bold", 12)
        texte.textLine(f"{classe.nom}")
        
        pdf.drawText(texte)

        pdf.setFont("Helvetica", 12)
        pdf.drawString(
            65,
            hauteur - 250,
            f"Année scolaire : {annee.libelle}",
        )
        pdf.drawString(
            65,
            hauteur - 280,
            f"Date d'inscription : {inscription.date_inscription}",
        )

        pdf.drawString(
            65,
            hauteur - 350,
            "La présente attestation est délivrée à l'intéressé(e) pour servir et valoir ce que de droit.",
        )

        pdf.drawString(60, hauteur - 500, "Fait à Bamako, le __/ __/ ____")
        
        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawString(415, hauteur - 500, "La Direction")
        
        pdf.showPage()

    pdf.save()
    buffer.seek(0)  # Replace le curseur au début du fichier en mémoire.

    return buffer   # Renvoie le fichier PDF à la fonction qui a appelé