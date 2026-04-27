from django.contrib import admin
from .models import Service, Poste, Employe


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['nom', 'description']
    search_fields = ['nom']


@admin.register(Poste)
class PosteAdmin(admin.ModelAdmin):
    list_display = ['titre', 'service', 'grille_salaire']
    list_filter  = ['service']


@admin.register(Employe)
class EmployeAdmin(admin.ModelAdmin):
    list_display  = ['matricule', 'nom_complet', 'service', 'poste', 'statut']
    list_filter   = ['statut', 'service']
    search_fields = ['matricule', 'utilisateur__first_name', 'utilisateur__last_name']
