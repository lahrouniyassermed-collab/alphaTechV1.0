from django.db import models
from django.conf import settings
from employees.models import Employe


class DemandeConge(models.Model):
    class TypeConge(models.TextChoices):
        ANNUEL       = 'ANNUEL',       'Conge annuel'
        MALADIE      = 'MALADIE',      'Conge maladie'
        EXCEPTIONNEL = 'EXCEPTIONNEL', 'Conge exceptionnel'
        MATERNITE    = 'MATERNITE',    'Conge maternite'
        SANS_SOLDE   = 'SANS_SOLDE',   'Conge sans solde'

    class Statut(models.TextChoices):
        BROUILLON = 'BROUILLON', 'Brouillon'
        SOUMISE   = 'SOUMISE',   'Soumise'
        EN_EXAMEN = 'EN_EXAMEN', "En cours d'examen"
        APPROUVEE = 'APPROUVEE', 'Approuvee'
        REFUSEE   = 'REFUSEE',   'Refusee'
        ANNULEE   = 'ANNULEE',   'Annulee'
        EN_COURS  = 'EN_COURS',  'En cours'
        TERMINEE  = 'TERMINEE',  'Terminee'

    employe      = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='conges')
    type_conge   = models.CharField(max_length=15, choices=TypeConge.choices)
    date_debut   = models.DateField()
    date_fin     = models.DateField()
    nb_jours     = models.PositiveIntegerField(default=0)
    motif        = models.TextField(blank=True)
    statut       = models.CharField(max_length=12, choices=Statut.choices, default=Statut.BROUILLON)
    valide_par   = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                      on_delete=models.SET_NULL, related_name='conges_valides')
    motif_refus  = models.TextField(blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Demande de conge'
        verbose_name_plural = 'Demandes de conge'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employe} — {self.get_type_conge_display()} ({self.date_debut} → {self.date_fin})"

    def save(self, *args, **kwargs):
        if self.date_debut and self.date_fin:
            delta = self.date_fin - self.date_debut
            self.nb_jours = delta.days + 1
        super().save(*args, **kwargs)
