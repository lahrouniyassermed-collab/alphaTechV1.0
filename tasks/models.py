from django.db import models
from django.conf import settings
from employees.models import Employe


class Tache(models.Model):
    class Priorite(models.TextChoices):
        BASSE   = 'BASSE',   'Basse'
        NORMALE = 'NORMALE', 'Normale'
        HAUTE   = 'HAUTE',   'Haute'
        URGENTE = 'URGENTE', 'Urgente'

    class Complexite(models.TextChoices):
        FAIBLE = 'FAIBLE', 'Faible'
        MOYENNE = 'MOYENNE', 'Moyenne'
        ELEVEE  = 'ELEVEE',  'Elevee'

    # Nombre max de tâches actives autorisées selon la complexité
    MAX_TACHES = {
        'FAIBLE':  4,
        'MOYENNE': 3,
        'ELEVEE':  2,
    }

    class Statut(models.TextChoices):
        CREEE    = 'CREEE',    'Creee'
        ASSIGNEE = 'ASSIGNEE', 'Assignee'
        EN_COURS = 'EN_COURS', 'En cours'
        TERMINEE = 'TERMINEE', 'Terminee'
        ANNULEE  = 'ANNULEE',  'Annulee'

    titre         = models.CharField(max_length=200)
    description   = models.TextField(blank=True)
    assigne_a     = models.ForeignKey(Employe, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='taches')
    cree_par      = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                       null=True, related_name='taches_creees')
    priorite      = models.CharField(max_length=8,  choices=Priorite.choices, default=Priorite.NORMALE)
    complexite    = models.CharField(max_length=8,  choices=Complexite.choices, default=Complexite.FAIBLE)
    statut        = models.CharField(max_length=10, choices=Statut.choices, default=Statut.CREEE)
    date_echeance = models.DateField(null=True, blank=True)
    date_fin      = models.DateField(null=True, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Tache'
        ordering = ['-created_at']

    def __str__(self):
        return self.titre

    @classmethod
    def taches_actives_count(cls, employe, exclude_pk=None):
        """Nombre de tâches actives (non terminées/annulées) pour un employé."""
        qs = cls.objects.filter(
            assigne_a=employe,
            statut__in=[cls.Statut.ASSIGNEE, cls.Statut.EN_COURS, cls.Statut.CREEE],
        )
        if exclude_pk:
            qs = qs.exclude(pk=exclude_pk)
        return qs.count()
