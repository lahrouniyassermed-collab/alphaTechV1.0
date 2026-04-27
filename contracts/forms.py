from django import forms
from .models import Contrat


class ContratForm(forms.ModelForm):
    class Meta:
        model = Contrat
        fields = ['employe', 'numero', 'type_contrat', 'date_debut',
                  'date_fin', 'salaire_brut', 'statut', 'description']
        widgets = {
            'employe':      forms.Select(attrs={'class': 'form-select'}),
            'numero':       forms.TextInput(attrs={'class': 'form-control'}),
            'type_contrat': forms.Select(attrs={'class': 'form-select'}),
            'date_debut':   forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_fin':     forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'salaire_brut': forms.NumberInput(attrs={'class': 'form-control'}),
            'statut':       forms.Select(attrs={'class': 'form-select'}),
            'description':  forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
