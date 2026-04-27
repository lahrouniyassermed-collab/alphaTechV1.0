from django.contrib import admin
from .models import Salaire

@admin.register(Salaire)
class SalaireAdmin(admin.ModelAdmin):
    list_display = ['employe', 'mois', 'annee', 'salaire_brut', 'primes', 'deductions', 'salaire_net']
    list_filter  = ['mois', 'annee']
