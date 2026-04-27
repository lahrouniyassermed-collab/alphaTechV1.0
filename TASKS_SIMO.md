# 🔐 Tâches pour Simo — Sécurité & Renforcement

> Projet : AlphaTech RH — Django 4.2
> Assigné à : **Simo**
> Priorité : Haute

---

## 🚀 Cloner et lancer le projet

```bash
git clone https://github.com/lahrouniyassermed-collab/alphaTechV1.0.git
cd alphaTechV1.0
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

👉 http://127.0.0.1:8000  
Login : `admin` / `admin123`

---

## 🎯 Ta mission : Implémenter la sécurité

Tu n'as pas à chercher les failles — elles sont déjà identifiées ci-dessous.
Ton rôle est de les **corriger et implémenter les protections** dans les fichiers indiqués.

---

## 📁 Fichiers à sécuriser

### 1. 🔴 `contracts/views.py` — Sécurité PDF (PRIORITÉ 1)

**Problème :** La génération PDF insère directement les données de l'employé et la description du contrat sans nettoyage. Si un champ contient du HTML ou des caractères spéciaux, ça peut corrompre le PDF ou injecter du contenu.

**Ce que tu dois faire :**

```python
# Ajouter en haut de contracts/views.py
from django.utils.html import strip_tags
import html

# Dans la fonction _build_contrat_pdf(c), avant d'utiliser les données :
# Nettoyer tous les champs texte libres avant de les mettre dans le PDF

description_safe = html.escape(strip_tags(c.description)) if c.description else ""
adresse_safe     = html.escape(strip_tags(emp.adresse))   if emp.adresse   else "—"
motif_safe       = html.escape(strip_tags(emp.utilisateur.first_name))
```

**Aussi :** Restreindre l'accès au PDF — seul le RH/Admin ou l'employé concerné peut télécharger son propre contrat :

```python
# Dans contrat_pdf(request, pk) — remplacer @login_required par :
@login_required
def contrat_pdf(request, pk):
    c = get_object_or_404(Contrat, pk=pk)
    # Vérifier que c'est l'employé concerné OU un gestionnaire
    est_concerne = hasattr(request.user, 'employe') and request.user.employe == c.employe
    if not (request.user.can_manage or est_concerne):
        messages.error(request, "Accès refusé : ce contrat ne vous appartient pas.")
        return redirect('dashboard:index')
    # ... reste du code
```

---

### 2. 🔴 `alphatech/settings.py` — Clé secrète + Configuration

**Ce que tu dois faire :**

```bash
pip install python-dotenv
```

Créer un fichier `.env` à la racine (ne jamais commiter ce fichier) :
```
SECRET_KEY=remplace-par-une-vraie-cle-generee
DEBUG=True
```

Générer une vraie clé secrète :
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Dans `alphatech/settings.py`, remplacer les lignes du haut par :
```python
from dotenv import load_dotenv
import os
load_dotenv()

SECRET_KEY = os.environ.get('SECRET_KEY', 'fallback-dev-key')
DEBUG = os.environ.get('DEBUG', 'True') == 'True'
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
```

Ajouter aussi ces en-têtes de sécurité à la fin du fichier :
```python
# Sécurité navigateur
X_FRAME_OPTIONS            = 'DENY'
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER  = True
SESSION_COOKIE_HTTPONLY    = True
SESSION_COOKIE_AGE         = 7200   # Expire après 2h d'inactivité
SESSION_SAVE_EVERY_REQUEST = True
```

---

### 3. 🟠 `accounts/views.py` — Protection contre le Brute Force login

**Ce que tu dois faire :**

```bash
pip install django-axes
```

Dans `settings.py`, ajouter :
```python
INSTALLED_APPS += ['axes']
MIDDLEWARE += ['axes.middleware.AxesMiddleware']
AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
]
AXES_FAILURE_LIMIT    = 5      # Bloquer après 5 tentatives échouées
AXES_COOLOFF_TIME     = 1      # 1 heure de blocage
AXES_LOCKOUT_TEMPLATE = 'accounts/lockout.html'
```

```bash
python manage.py migrate
```

Créer `accounts/templates/accounts/lockout.html` :
```html
{% extends 'base.html' %}
{% block content %}
<div class="alert alert-danger text-center mt-5">
  <h4>Compte temporairement bloqué</h4>
  <p>Trop de tentatives échouées. Réessayez dans 1 heure.</p>
</div>
{% endblock %}
```

---

### 4. 🟠 `accounts/models.py` — Validation des photos uploadées

**Problème :** Le champ `photo` accepte n'importe quel fichier sans vérifier son vrai type.

**Ce que tu dois faire :**

Créer `accounts/validators.py` :
```python
from django.core.exceptions import ValidationError

def valider_image(fichier):
    # Vérifier la taille (max 2 Mo)
    if fichier.size > 2 * 1024 * 1024:
        raise ValidationError("L'image ne doit pas dépasser 2 Mo.")

    # Vérifier l'extension
    extensions_autorisees = ['.jpg', '.jpeg', '.png', '.webp']
    import os
    ext = os.path.splitext(fichier.name)[1].lower()
    if ext not in extensions_autorisees:
        raise ValidationError(f"Extension non autorisée. Utilisez : {', '.join(extensions_autorisees)}")
```

Dans `accounts/models.py` :
```python
from .validators import valider_image

photo = models.ImageField(
    upload_to='photos/',
    blank=True,
    null=True,
    validators=[valider_image]
)
```

---

### 5. 🟠 `leaves/views.py` + `tasks/views.py` — Vérification des permissions

**Problème :** Un employé pourrait accéder aux congés ou tâches d'un autre employé en changeant l'ID dans l'URL (ex: `/leaves/5/`).

**Ce que tu dois faire dans `leaves/views.py` :**
```python
@login_required
def conge_detail(request, pk):
    c = get_object_or_404(DemandeConge, pk=pk)
    # Vérifier que c'est son propre congé OU qu'il est gestionnaire
    if not request.user.can_manage and c.employe.utilisateur != request.user:
        messages.error(request, "Accès refusé.")
        return redirect('leaves:list')
    ...
```

Même logique à appliquer dans `conge_approuver`, `conge_refuser`, `conge_annuler`.

---

## ➕ Fonctionnalités supplémentaires à implémenter

### 6. 📋 Journal d'activité (Audit Log)

Créer un modèle `JournalActivite` dans une nouvelle app `audit/` :

```python
class JournalActivite(models.Model):
    utilisateur  = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True)
    action       = models.CharField(max_length=200)   # ex: "Contrat CTR-001 créé"
    module       = models.CharField(max_length=50)    # ex: "contracts"
    objet_id     = models.PositiveIntegerField(null=True, blank=True)
    ip_address   = models.GenericIPAddressField(null=True, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
```

L'idée : chaque fois qu'un RH crée/modifie/supprime quelque chose, on enregistre qui a fait quoi et depuis quelle IP. Ça permet de tracer les actions en cas de problème.

---

### 7. 🔑 Page "Changer mon mot de passe"

Django a déjà les vues intégrées. Ajouter dans `accounts/urls.py` :
```python
from django.contrib.auth import views as auth_views

urlpatterns += [
    path('password/change/', auth_views.PasswordChangeView.as_view(
        template_name='accounts/password_change.html',
        success_url='/accounts/profil/'
    ), name='password_change'),
]
```

Créer le template correspondant avec un formulaire Bootstrap.

---

### 8. 📤 Export Excel des employés / congés

Très utile pour la prof et pour la présentation :

```bash
pip install openpyxl
```

Créer une vue `employees/views.py` :
```python
from django.http import HttpResponse
import openpyxl

@login_required
def export_employes_excel(request):
    if not request.user.can_manage:
        return redirect('employees:list')
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Employés AlphaTech"
    ws.append(["Matricule", "Nom", "Prénom", "Service", "Poste", "Date embauche", "Ancienneté", "Statut"])
    for emp in Employe.objects.select_related('service', 'poste', 'utilisateur'):
        ws.append([
            emp.matricule,
            emp.utilisateur.last_name,
            emp.utilisateur.first_name,
            str(emp.service),
            str(emp.poste),
            str(emp.date_embauche),
            f"{emp.anciennete} an(s)",
            emp.get_statut_display(),
        ])
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="employes_alphatech.xlsx"'
    wb.save(response)
    return response
```

Ajouter le bouton "Exporter Excel" dans `employees/templates/employees/list.html`.

---

## ✅ Checklist Simo

- [ ] PDF sécurisé (nettoyage données + contrôle d'accès)
- [ ] SECRET_KEY dans `.env`
- [ ] En-têtes de sécurité ajoutés dans settings.py
- [ ] `django-axes` installé + testé (brute force bloqué après 5 essais)
- [ ] Validateur photo installé
- [ ] Contrôle d'accès ajouté dans leaves/views.py
- [ ] Journal d'activité (optionnel mais bien vu)
- [ ] Page "Changer mot de passe" fonctionnelle
- [ ] Export Excel employés fonctionnel
- [ ] `python manage.py check` → 0 erreur

---

*AlphaTech — Mission Simo — Avril 2026*
