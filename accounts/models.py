from django.contrib.auth.models import AbstractUser
from django.db import models
from .validators import valider_image


class Utilisateur(AbstractUser):
    class Role(models.TextChoices):
        ADMIN   = 'ADMIN',   'Administrateur'
        RH      = 'RH',      'Gestionnaire RH'
        EMPLOYE = 'EMPLOYE', 'Employe'

    role = models.CharField(
        max_length=10, choices=Role.choices,
        default=Role.EMPLOYE, verbose_name='Role'
    )
    telephone   = models.CharField(max_length=20, blank=True)
    photo       = models.ImageField(upload_to='photos/', blank=True, null=True, validators=[valider_image])
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_rh(self):
        return self.role == self.Role.RH

    @property
    def can_manage(self):
        return self.role in (self.Role.ADMIN, self.Role.RH)