from django import forms
from .models import Salaire

class SalaireForm(forms.ModelForm):
    class Meta:
        model  = Salaire
        fields = ['employe', 'mois', 'annee', 'salaire_brut', 'primes', 'deductions', 'note']
        widgets = {
            'employe':      forms.Select(attrs={'class': 'form-select'}),
            'mois':         forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 12}),
            'annee':        forms.NumberInput(attrs={'class': 'form-control', 'min': 2000}),
            'salaire_brut': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'primes':       forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'deductions':   forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'note':         forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
