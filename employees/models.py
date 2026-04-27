from django.db import models
from django.conf import settings


class Service(models.Model):
    nom         = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Service'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Poste(models.Model):
    titre            = models.CharField(max_length=100)
    service          = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, related_name='postes')
    grille_salaire   = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    description      = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Poste'
        ordering = ['titre']

    def __str__(self):
        return f"{self.titre} — {self.service}"


class Employe(models.Model):
    class Statut(models.TextChoices):
        ACTIF        = 'ACTIF',        'Actif'
        CONGE        = 'CONGE',        'En conge'
        SUSPENDU     = 'SUSPENDU',     'Suspendu'
        FORMATION    = 'FORMATION',    'En formation'
        DEMISSIONNE  = 'DEMISSIONNE',  'Demissionnaire'
        LICENCIE     = 'LICENCIE',     'Licencie'
        RETRAITE     = 'RETRAITE',     'Retraite'

    utilisateur    = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                          related_name='employe', verbose_name='Compte')
    matricule      = models.CharField(max_length=20, unique=True)
    date_naissance = models.DateField(null=True, blank=True)
    adresse        = models.TextField(blank=True)
    date_embauche  = models.DateField()
    service        = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, related_name='employes')
    poste          = models.ForeignKey(Poste, on_delete=models.SET_NULL, null=True, related_name='employes')
    statut         = models.CharField(max_length=15, choices=Statut.choices, default=Statut.ACTIF)
    numero_urgence = models.CharField(max_length=20, blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Employe'
        verbose_name_plural = 'Employes'
        ordering = ['utilisateur__last_name']

    def __str__(self):
        return f"[{self.matricule}] {self.utilisateur.get_full_name()}"

    @property
    def nom_complet(self):
        return self.utilisateur.get_full_name()

    @property
    def email(self):
        return self.utilisateur.email

    @property
    def anciennete(self):
        """Années complètes d'ancienneté depuis la date d'embauche."""
        from django.utils import timezone
        today = timezone.now().date()
        return (today - self.date_embauche).days // 365

    @property
    def jours_conge_annuels(self):
        """Droit aux congés annuels selon l'ancienneté (Code du travail marocain)."""
        a = self.anciennete
        if a < 2:
            return 18
        elif a < 5:
            return 22
        else:
            return 26

    def solde_conge_disponible(self, annee=None):
        """Jours de congé annuel restants pour l'année donnée."""
        from django.utils import timezone
        from leaves.models import DemandeConge
        if annee is None:
            annee = timezone.now().year
        conges_pris = self.conges.filter(
            type_conge=DemandeConge.TypeConge.ANNUEL,
            statut__in=[DemandeConge.Statut.APPROUVEE, DemandeConge.Statut.EN_COURS],
            date_debut__year=annee,
        ).aggregate(total=models.Sum('nb_jours'))['total'] or 0
        return self.jours_conge_annuels - conges_pris
