from django import forms
from .models import Employe, Service, Poste
from accounts.forms import UtilisateurCreateForm


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['nom', 'description']
        widgets = {
            'nom':         forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class PosteForm(forms.ModelForm):
    class Meta:
        model = Poste
        fields = ['titre', 'service', 'grille_salaire', 'description']
        widgets = {
            'titre':          forms.TextInput(attrs={'class': 'form-control'}),
            'service':        forms.Select(attrs={'class': 'form-select'}),
            'grille_salaire': forms.NumberInput(attrs={'class': 'form-control'}),
            'description':    forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class EmployeForm(forms.ModelForm):
    class Meta:
        model = Employe
        fields = ['matricule', 'date_naissance', 'adresse', 'date_embauche',
                  'service', 'poste', 'statut', 'numero_urgence']
        widgets = {
            'matricule':      forms.TextInput(attrs={'class': 'form-control'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'adresse':        forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'date_embauche':  forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'service':        forms.Select(attrs={'class': 'form-select'}),
            'poste':          forms.Select(attrs={'class': 'form-select'}),
            'statut':         forms.Select(attrs={'class': 'form-select'}),
            'numero_urgence': forms.TextInput(attrs={'class': 'form-control'}),
        }
