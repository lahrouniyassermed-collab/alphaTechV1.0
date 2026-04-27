from django import forms
from .models import DemandeConge


class DemandeCongeForm(forms.ModelForm):
    class Meta:
        model = DemandeConge
        fields = ['type_conge', 'date_debut', 'date_fin', 'motif']
        widgets = {
            'type_conge': forms.Select(attrs={'class': 'form-select'}),
            'date_debut': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_fin':   forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'motif':      forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, employe=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._employe = employe

    def clean(self):
        cd = super().clean()
        date_debut = cd.get('date_debut')
        date_fin   = cd.get('date_fin')
        type_conge = cd.get('type_conge')

        if date_debut and date_fin:
            if date_fin < date_debut:
                raise forms.ValidationError("La date de fin doit être postérieure à la date de début.")

            if type_conge == DemandeConge.TypeConge.ANNUEL and self._employe:
                nb_demandes = (date_fin - date_debut).days + 1
                solde = self._employe.solde_conge_disponible()
                if nb_demandes > solde:
                    raise forms.ValidationError(
                        f"Solde insuffisant. Vous avez droit à {solde} jour(s) de congé annuel "
                        f"(ancienneté : {self._employe.anciennete} an(s), "
                        f"droit total : {self._employe.jours_conge_annuels} j). "
                        f"Demande : {nb_demandes} jour(s)."
                    )
        return cd


class RefusForm(forms.Form):
    motif_refus = forms.CharField(
        label='Motif du refus',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        required=True
    )
