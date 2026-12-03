
from django.core.management.base import BaseCommand, CommandError
from pathlib import Path
from openpyxl import load_workbook

from django.db import IntegrityError, transaction
from django.core.exceptions import ObjectDoesNotExist

from core.models import (
    AnneeScolaire,
    Enseignant,
    Classe,
    Eleve,
    Inscription,
    Matiere,
    Note
)

class Command(BaseCommand):

    help = "Importer les données scolaires depuis un fichier Excel"

    def add_arguments(self, parser):
        parser.add_argument(
            "excel_file_path",
            type=str,
            help="Chemin vers le fichier Excel à importer"
        )

    def handle(self, *args, **options):

        fichier = Path(options["excel_file_path"])

        if not fichier.is_file():
            raise CommandError(
                f"Le fichier '{fichier}' est introuvable."
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f"Fichier trouvé : {fichier}"
            )
        )
        
        classeur = load_workbook(
            fichier,
            read_only=True,
            data_only=True
        )
        
        for feuille in classeur.worksheets:

            if feuille.title == "AnneesScolaires":
                # importer_annees_scolaires(feuille)  
                traiter_lignes(feuille, importer_annee_scolaire)
            elif feuille.title == "Enseignants":
                # importer_enseignants(feuille)
                traiter_lignes(feuille, importer_enseignant)
            elif feuille.title == "Eleves":
                # importer_eleves(feuille)
                traiter_lignes(feuille, importer_eleve)
            elif feuille.title == "Matieres":
                # importer_matieres(feuille)
                traiter_lignes(feuille, importer_matiere)
            elif feuille.title == "Classes":
                # importer_classes(feuille)
                traiter_lignes(feuille, importer_classe)
            elif feuille.title == "Inscriptions":
                # importer_inscriptions(feuille)
                traiter_lignes(feuille, importer_inscription)
            elif feuille.title == "Notes":
                # importer_notes(feuille)
                traiter_lignes(feuille, importer_note)
                
        
        self.stdout.write("\n--- Vérification des données ---")
        verifier_comptages(self, classeur)

        classeur.close()
        


def lire_lignes(feuille):

    entetes = next(
        feuille.iter_rows(
            min_row=1,
            max_row=1,
            values_only=True
        ),
        None
    )

    if not entetes:
        return

    for ligne in feuille.iter_rows(min_row=2, values_only=True):

        if all(valeur is None for valeur in ligne):     # Permet de sauter les lignes vide dans le fichier excel
            continue

        donnees = dict(zip(entetes, ligne))

        yield donnees
        
def traiter_lignes(feuille, fonction_importation):
    for numero, donnees in enumerate(lire_lignes(feuille), start=2):

        try:
            with transaction.atomic():
                fonction_importation(donnees)

        except (
            IntegrityError,
            ObjectDoesNotExist,
            ValueError,
            KeyError
        ) as erreur:

            print(
                f"Erreur dans {feuille.title}, "
                f"ligne {numero} : {erreur}"
            )


def importer_annee_scolaire(donnees):

    AnneeScolaire.objects.get_or_create(
        id=donnees["id"],
        defaults={
            "libelle": donnees["libelle"],
            "date_debut": donnees["date_debut"],
            "date_fin": donnees["date_fin"]
        }
    )
    
def importer_enseignant(donnees):

    Enseignant.objects.get_or_create(
        id=donnees["id"],
        defaults={
            "matricule": donnees["matricule"],
            "nom": donnees["nom"],
            "prenom": donnees["prenom"],
            "telephone": donnees["telephone"]
        }
    )
        
def importer_eleve(donnees):

    Eleve.objects.get_or_create(
        id=donnees["id"],
        defaults={
            "matricule": donnees["matricule"],
            "nom": donnees["nom"],
            "prenom": donnees["prenom"],
            "date_naissance": donnees["date_naissance"],
            "sexe": donnees["sexe"]
        }
    )
        
def importer_matiere(donnees):

    Matiere.objects.get_or_create(
        id=donnees["id"],
        defaults={
            "code": donnees["code"],
            "libelle": donnees["libelle"]
        }
    )

def importer_classe(donnees):

    annee_scolaire_id = AnneeScolaire.objects.get(
        id=donnees["annee_scolaire_id"]
    )

    enseignant_id = Enseignant.objects.get(
        id=donnees["enseignant_id"]
    )

    Classe.objects.get_or_create(
        id=donnees["id"],
        defaults={
            "annee_scolaire_id": annee_scolaire_id,
            "enseignant_id": enseignant_id,
            "niveau": donnees["niveau"],
            "nom": donnees["nom"]
        }
    )
        
def importer_inscription(donnees):

    eleve_id = Eleve.objects.get(
        id=donnees["eleve_id"]
    )

    classe_id = Classe.objects.get(
        id=donnees["classe_id"]
    )

    Inscription.objects.get_or_create(
        id=donnees["id"],
        defaults={
            "eleve_id": eleve_id,
            "classe_id": classe_id,
            "date_inscription": donnees["date_inscription"],
            "statut": donnees["statut"]
        }
    )
        
def importer_note(donnees):

    inscription_id = Inscription.objects.get(
        id=donnees["inscription_id"]
    )

    matiere_id = Matiere.objects.get(
        id=donnees["matiere_id"]
    )

    Note.objects.get_or_create(
        id=donnees["id"],
        defaults={
            "inscription_id": inscription_id,
            "matiere_id": matiere_id,
            "valeur": donnees["valeur"],
            "evaluation": donnees["evaluation"],
            "date_evaluation": donnees["date_evaluation"]
        }
    )
    
    
        
def verifier_comptages(self, classeur):

    correspondances = {
        "AnneesScolaires": AnneeScolaire,
        "Enseignants": Enseignant,
        "Classes": Classe,
        "Eleves": Eleve,
        "Inscriptions": Inscription,
        "Matieres": Matiere,
        "Notes": Note
    }

    for feuille in classeur.worksheets:

        modele = correspondances[feuille.title]

        nombre_excel = sum(
            1 for _ in lire_lignes(feuille)
        )

        nombre_base = modele.objects.count()

        self.stdout.write(
            f"{feuille.title} : "
            f"Excel = {nombre_excel} | "
            f"Base de données = {nombre_base}"
        )