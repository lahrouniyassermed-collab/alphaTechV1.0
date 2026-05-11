from django.db import models
from accounts.models import Utilisateur


class JournalActivite(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=200)
    module = models.CharField(max_length=50)
    objet_id = models.PositiveIntegerField(null=True, blank=True)
    objet_repr = models.CharField(max_length=200, blank=True)  # ⬅️ AJOUTE CETTE LIGNE
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Journal d\'activite'
        verbose_name_plural = 'Journaux d\'activite'
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.created_at:%Y-%m-%d %H:%M}] {self.module} - {self.action}"