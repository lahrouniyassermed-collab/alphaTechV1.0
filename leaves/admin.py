from django.contrib import admin
from .models import DemandeConge

@admin.register(DemandeConge)
class DemandeCongeAdmin(admin.ModelAdmin):
    list_display  = ['employe', 'type_conge', 'date_debut', 'date_fin', 'nb_jours', 'statut']
    list_filter   = ['statut', 'type_conge']
    search_fields = ['employe__utilisateur__last_name']
