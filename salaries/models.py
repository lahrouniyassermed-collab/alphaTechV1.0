from django.db import models
from employees.models import Employe


class Salaire(models.Model):
    employe       = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='salaires')
    mois          = models.PositiveSmallIntegerField()
    annee         = models.PositiveIntegerField()
    salaire_brut  = models.DecimalField(max_digits=10, decimal_places=2)
    primes        = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deductions    = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    salaire_net   = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    note          = models.TextField(blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Salaire'
        unique_together = ('employe', 'mois', 'annee')
        ordering = ['-annee', '-mois']

    def __str__(self):
        return f"{self.employe} — {self.mois:02d}/{self.annee}"

    def calculer_net(self):
        self.salaire_net = self.salaire_brut + self.primes - self.deductions
        return self.salaire_net

    def save(self, *args, **kwargs):
        self.calculer_net()
        super().save(*args, **kwargs)
