from django.contrib import admin

# Register your models here.


from django.contrib import admin
from django.http import HttpResponse

from .models import Inscription
from .inscription_pdf import generer_attestations

from django.urls import path, reverse
from django.shortcuts import get_object_or_404
from django.template.response import TemplateResponse
from django.http import HttpResponse
from django.utils.html import format_html


# L'action personnalisée
@admin.action(description="Générer les attestations PDF")
def action_generer_attestations(modeladmin, request, queryset):
    pdf = generer_attestations(queryset)

    # Envoyer le PDF au navigateur
    response = HttpResponse(
        pdf.getvalue(),
        content_type="application/pdf",
    )
    
    # Indique au navigateur de proposer le téléchargement du fichier avec le nom
    response["Content-Disposition"] = (
        'attachment; filename="Attestations_inscription.pdf"'
    )

    return response


# Enregistrer l'action dans l'administration
@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    
    # Surcharge de cette méthode (override) (pour ajouter notre lien dans les champs a lecture seule)
    def get_readonly_fields(self, request, obj=None):
        champs = list(super().get_readonly_fields(request, obj))

        if obj is not None:
            champs.append("lien_attestation")

        return champs
    
    list_display = (
        "eleve",
        "classe",
        "date_inscription",
        "statut",
    )
    actions = [action_generer_attestations]     #Enregistre notre action personnalisée dans la liste déroulante.
    
    def get_urls(self):
        urls = super().get_urls()

        urls_personnalisees = [
            path(
                "<path:object_id>/attestation/",
                self.admin_site.admin_view(self.attestation_to_modify_view),
                name="core_inscription_attestation",
            ),
        ]

        return urls_personnalisees + urls


    def attestation_to_modify_view(self, request, object_id):
        inscription = get_object_or_404(
            self.get_queryset(request),
            pk=object_id,
        )

        # Pour créer un queryset contenant uniquement cette inscription pour la fonction
        pdf = generer_attestations(
            Inscription.objects.filter(pk=inscription.pk)
        )

        response = HttpResponse(
            pdf.getvalue(),
            content_type="application/pdf",
        )
        response["Content-Disposition"] = (
            f'attachment; filename="Attestation_{inscription.eleve.nom}_{inscription.eleve.prenom}.pdf"'
        )

        return response
    
    def lien_attestation(self, obj):
        if obj is None:
            return "Enregistre d'abord l'inscription."

        # On retrouve l'url a partir de son nom
        url = reverse(
            "admin:core_inscription_attestation",
            args=[obj.pk],
        )

        # On construit un element HTML (lien) qui pointe vers l'url et fait un echappement
        return format_html(
            '<a href="{}">Télécharger l’attestation PDF</a>',
            url,
        )

    lien_attestation.short_description = "Attestation PDF"