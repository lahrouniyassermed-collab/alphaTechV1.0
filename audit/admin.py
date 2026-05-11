from django.contrib import admin
from .models import JournalActivite


@admin.register(JournalActivite)
class JournalActiviteAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour le journal d'activité.
    Permet de visualiser et filtrer les actions des utilisateurs.
    """
    list_display = ('created_at', 'utilisateur', 'action', 'module', 'ip_address')
    list_filter = ('module', 'created_at')
    search_fields = ('action', 'objet_repr', 'utilisateur__username')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Informations principales', {
            'fields': ('utilisateur', 'action', 'module')
        }),
        ('Détails objet', {
            'fields': ('objet_id', 'objet_repr')
        }),
        ('Informations techniques', {
            'fields': ('ip_address', 'created_at')
        }),
    )
    
    def has_add_permission(self, request):
        """Empêche l'ajout manuel de journaux."""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Empêche la modification des journaux."""
        return False