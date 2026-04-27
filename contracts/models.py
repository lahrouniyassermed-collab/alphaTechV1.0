from django.db import models
from employees.models import Employe


class Contrat(models.Model):
    class Type(models.TextChoices):
        CDI    = 'CDI',    'CDI'
        CDD    = 'CDD',    'CDD'
        INTERIM = 'INTERIM','Interim'
        STAGE  = 'STAGE',  'Stage'

    class Statut(models.TextChoices):
        BROUILLON  = 'BROUILLON',  'Brouillon'
        ATTENTE    = 'ATTENTE',    'En attente de signature'
        ACTIF      = 'ACTIF',      'Actif'
        SUSPENDU   = 'SUSPENDU',   'Suspendu'
        EXPIRE     = 'EXPIRE',     'Expire'
        RESILIE    = 'RESILIE',    'Resilie'
        ARCHIVE    = 'ARCHIVE',    'Archive'

    employe       = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='contrats')
    numero        = models.CharField(max_length=30, unique=True)
    type_contrat  = models.CharField(max_length=10, choices=Type.choices)
    date_debut    = models.DateField()
    date_fin      = models.DateField(null=True, blank=True)
    salaire_brut  = models.DecimalField(max_digits=10, decimal_places=2)
    statut        = models.CharField(max_length=12, choices=Statut.choices, default=Statut.BROUILLON)
    description   = models.TextField(blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Contrat'
        ordering = ['-date_debut']

    def __str__(self):
        return f"{self.numero} — {self.employe} ({self.type_contrat})"
