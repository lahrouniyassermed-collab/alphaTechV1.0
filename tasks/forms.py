from django import forms
from .models import Tache


class TacheForm(forms.ModelForm):
    class Meta:
        model  = Tache
        fields = ['titre', 'description', 'assigne_a', 'complexite', 'priorite', 'statut', 'date_echeance']
        widgets = {
            'titre':         forms.TextInput(attrs={'class': 'form-control'}),
            'description':   forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'assigne_a':     forms.Select(attrs={'class': 'form-select'}),
            'complexite':    forms.Select(attrs={'class': 'form-select'}),
            'priorite':      forms.Select(attrs={'class': 'form-select'}),
            'statut':        forms.Select(attrs={'class': 'form-select'}),
            'date_echeance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def get_charge_warning(self):
        """
        Retourne un message d'avertissement (non bloquant) si l'employé
        est chargé, ou None si tout va bien.
        """
        employe    = self.cleaned_data.get('assigne_a')
        complexite = self.cleaned_data.get('complexite') or Tache.Complexite.FAIBLE
        if employe:
            max_autorise = Tache.MAX_TACHES.get(complexite, 4)
            exclude_pk   = self.instance.pk if self.instance.pk else None
            actives      = Tache.taches_actives_count(employe, exclude_pk=exclude_pk)
            if actives >= max_autorise:
                return (
                    f"⚠️ {employe.nom_complet} a déjà {actives} tâche(s) active(s) "
                    f"pour une complexité {complexite} (max recommandé : {max_autorise}). "
                    f"Pensez à redistribuer cette tâche."
                )
        return None
