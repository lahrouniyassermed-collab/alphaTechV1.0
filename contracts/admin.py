from django.contrib import admin
from .models import Contrat

@admin.register(Contrat)
class ContratAdmin(admin.ModelAdmin):
    list_display  = ['numero', 'employe', 'type_contrat', 'date_debut', 'date_fin', 'salaire_brut', 'statut']
    list_filter   = ['type_contrat', 'statut']
    search_fields = ['numero', 'employe__utilisateur__last_name']
