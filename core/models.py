from django.db import models

# Create your models here.
class AnneeScolaire(models.Model):
    libelle = models.CharField(max_length=50)
    date_debut = models.DateField()
    date_fin = models.DateField()

    def __str__(self):
        return self.libelle


class Enseignant(models.Model):
    matricule = models.CharField(max_length=30, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.nom} {self.prenom}"


class Classe(models.Model):
    annee_scolaire = models.ForeignKey(
        AnneeScolaire,
        on_delete=models.CASCADE,
        related_name="classes"
    )
    enseignant = models.ForeignKey(
        Enseignant,
        on_delete=models.CASCADE,
        related_name="classes"
    )
    niveau = models.IntegerField()
    nom = models.CharField(max_length=100)

    def __str__(self):
        return self.nom


class Eleve(models.Model):
    matricule = models.CharField(max_length=30, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    sexe = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.nom} {self.prenom}"


class Inscription(models.Model):
    eleve = models.ForeignKey(
        Eleve,
        on_delete=models.CASCADE,
        related_name="inscriptions"
    )
    classe = models.ForeignKey(
        Classe,
        on_delete=models.CASCADE,
        related_name="inscriptions"
    )
    date_inscription = models.DateField()
    statut = models.CharField(max_length=50)

    def __str__(self):
        return f"Inscription de {self.eleve}"


class Matiere(models.Model):
    code = models.CharField(max_length=20, unique=True)
    libelle = models.CharField(max_length=100)

    def __str__(self):
        return self.libelle


class Note(models.Model):
    inscription = models.ForeignKey(
        Inscription,
        on_delete=models.CASCADE,
        related_name="notes"
    )
    matiere = models.ForeignKey(
        Matiere,
        on_delete=models.CASCADE,
        related_name="notes"
    )
    valeur = models.DecimalField(max_digits=5, decimal_places=2)
    evaluation = models.CharField(max_length=100)
    date_evaluation = models.DateField()

    def __str__(self):
        return f"{self.inscription} - {self.matiere} : {self.valeur}"
