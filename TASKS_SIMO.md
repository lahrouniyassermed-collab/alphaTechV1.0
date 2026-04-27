# 🔐 Tâches pour Simo — Sécurité & Audit

> Projet : AlphaTech RH — Django 4.2  
> Assigné à : **Simo**  
> Priorité : Critique

---

## 🚀 Comment lancer le projet

```bash
git clone https://github.com/<username>/alphatech-rh.git
cd alphatech-rh
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Ouvrir : http://127.0.0.1:8000  
Login admin : `admin` / `admin123`  
Login RH    : `rh` / `rh1234`

---

## 🎯 Ta mission : Sécuriser l'application AlphaTech

Tu dois trouver et corriger les **failles de sécurité** dans ce projet Django.  
Ci-dessous, la liste des vulnérabilités connues et confirmées — avec leur niveau de danger et comment les corriger.

---

## 🔴 Failles CRITIQUES — Corriger en priorité absolue

### 1. SECRET_KEY hardcodée dans le code source

**Fichier :** `alphatech/settings.py` ligne 5  
**Problème :** La clé secrète Django est écrite en clair dans le code. N'importe qui qui voit le repo peut compromettre toutes les sessions et les cookies.

```python
# ❌ ACTUELLEMENT (dangereux)
SECRET_KEY = 'django-insecure-alphatech-solutions-emsi-2026-change-in-production'
```

**Correction :**
```bash
pip install python-dotenv
```

Créer un fichier `.env` (déjà dans `.gitignore` ✅) :
```
SECRET_KEY=une-cle-secrete-tres-longue-et-aleatoire-generee-ici
DEBUG=False
```

Dans `settings.py` :
```python
from dotenv import load_dotenv
import os
load_dotenv()

SECRET_KEY = os.environ.get('SECRET_KEY')
DEBUG = os.environ.get('DEBUG', 'False') == 'True'
```

Générer une vraie clé secrète :
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

### 2. `DEBUG = True` exposé + `ALLOWED_HOSTS = ['*']`

**Fichier :** `alphatech/settings.py`  
**Problème :** En mode DEBUG, Django affiche toutes les variables d'environnement, le code source et la configuration interne en cas d'erreur. `ALLOWED_HOSTS = ['*']` accepte n'importe quel domaine.

**Correction :**
```python
DEBUG = os.environ.get('DEBUG', 'False') == 'True'
ALLOWED_HOSTS = ['localhost', '127.0.0.1']
# En production : ALLOWED_HOSTS = ['alphatech.ma', 'www.alphatech.ma']
```

---

### 3. Mots de passe en clair dans `README.md`

**Fichier :** `README.md`  
**Problème :** Les mots de passe de tous les comptes sont écrits dans le README public. Même si c'est un projet académique, c'est une très mauvaise habitude.

**Correction :**
- Supprimer la colonne "Mot de passe" du README public
- Utiliser un fichier `CREDENTIALS.md` exclu du git (ajouter dans `.gitignore`)
- Ou créer un script `setup_dev.py` qui crée les comptes avec des mots de passe aléatoires

---

## 🟠 Failles IMPORTANTES — À corriger

### 4. Pas de protection contre le Brute Force sur le login

**Fichier :** `accounts/views.py`  
**Problème :** Aucune limite sur les tentatives de connexion. Un attaquant peut essayer des milliers de mots de passe automatiquement.

**Correction — avec `django-axes` :**
```bash
pip install django-axes
```

Dans `settings.py` :
```python
INSTALLED_APPS += ['axes']

MIDDLEWARE += ['axes.middleware.AxesMiddleware']

AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
]

AXES_FAILURE_LIMIT    = 5       # Bloquer après 5 échecs
AXES_COOLOFF_TIME     = 0.5     # 30 minutes de blocage
AXES_LOCKOUT_CALLABLE = None    # Rediriger vers page de blocage
```

```bash
python manage.py migrate  # axes crée ses tables
```

---

### 5. Upload de photos sans validation du type de fichier

**Fichier :** `accounts/models.py` — champ `photo`  
**Problème :** Le champ `photo = models.ImageField(...)` accepte n'importe quel fichier si Pillow ne vérifie pas correctement. Un attaquant pourrait uploader un fichier `.php` ou un script malveillant.

**Correction — Créer un validateur :**
```python
# accounts/validators.py
from django.core.exceptions import ValidationError
import magic  # pip install python-magic-bin (Windows)

def valider_image(fichier):
    mime = magic.from_buffer(fichier.read(1024), mime=True)
    fichier.seek(0)
    types_autorises = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if mime not in types_autorises:
        raise ValidationError(f"Type de fichier non autorisé : {mime}. Utilisez JPEG, PNG, GIF ou WebP.")
    if fichier.size > 2 * 1024 * 1024:  # 2 Mo max
        raise ValidationError("L'image ne doit pas dépasser 2 Mo.")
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

### 6. Pas de timeout de session

**Fichier :** `alphatech/settings.py`  
**Problème :** Les sessions ne expirent jamais. Si un employé oublie de se déconnecter sur un ordinateur partagé, n'importe qui peut accéder à son compte.

**Correction :**
```python
# Session expire après 2 heures d'inactivité
SESSION_COOKIE_AGE     = 7200        # 2 heures en secondes
SESSION_SAVE_EVERY_REQUEST = True    # Réinitialise le timer à chaque requête
SESSION_COOKIE_HTTPONLY = True       # Inaccessible depuis JavaScript
SESSION_COOKIE_SECURE   = False      # Mettre True si HTTPS activé
```

---

### 7. Pas de Content Security Policy (CSP)

**Problème :** Sans CSP, le navigateur accepte des scripts de n'importe quelle source (risque XSS).

**Correction :**
```bash
pip install django-csp
```

Dans `settings.py` :
```python
MIDDLEWARE += ['csp.middleware.CSPMiddleware']

CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC  = ("'self'", "'unsafe-inline'")  # Bootstrap nécessite inline
CSP_STYLE_SRC   = ("'self'", "'unsafe-inline'", "https://cdn.jsdelivr.net")
CSP_IMG_SRC     = ("'self'", "data:")
CSP_FONT_SRC    = ("'self'", "https://cdn.jsdelivr.net")
```

---

## 🟡 Failles MOYENNES — Améliorations recommandées

### 8. Interface Admin Django accessible sans restriction d'IP

**Problème :** `/admin/` est accessible depuis n'importe quelle adresse IP.

**Correction — Restreindre par IP dans `alphatech/urls.py` :**
```python
from django.contrib import admin
from django.http import Http404

class AdminSite(admin.AdminSite):
    def has_permission(self, request):
        ip = request.META.get('REMOTE_ADDR')
        ips_autorisees = ['127.0.0.1', '::1']  # Ajouter IPs de confiance
        if ip not in ips_autorisees:
            raise Http404
        return super().has_permission(request)
```

---

### 9. Injection dans la génération PDF

**Fichier :** `contracts/views.py` — fonction `_build_contrat_pdf`  
**Problème :** La description du contrat (`c.description`) est insérée directement dans le PDF via ReportLab. Si elle contient des balises HTML malformées, cela peut planter la génération ou, dans des cas rares, injecter du contenu.

**Correction :**
```python
from django.utils.html import strip_tags
import html

# Dans _build_contrat_pdf, avant d'utiliser c.description :
description_safe = html.escape(strip_tags(c.description))
```

---

### 10. En-têtes de sécurité HTTP manquants

**Correction — Ajouter dans `settings.py` :**
```python
# Protection clickjacking
X_FRAME_OPTIONS = 'DENY'

# Forcer HTTPS (activer en production)
# SECURE_SSL_REDIRECT = True
# SECURE_HSTS_SECONDS = 31536000
# SECURE_HSTS_INCLUDE_SUBDOMAINS = True

# Protection XSS navigateur
SECURE_BROWSER_XSS_FILTER   = True
SECURE_CONTENT_TYPE_NOSNIFF = True
```

---

## 🧪 Comment tester la sécurité

### Outils à utiliser

```bash
# 1. Django security check intégré
python manage.py check --deploy

# 2. Safety — vérifie les dépendances avec des CVE connues
pip install safety
safety check

# 3. Bandit — analyse statique du code Python pour les failles
pip install bandit
bandit -r . --exclude ./venv

# 4. OWASP ZAP (interface graphique)
# Télécharger sur : https://www.zaproxy.org/
# Pointer sur http://127.0.0.1:8000 et lancer le scan automatique
```

### Test manuel du brute force (avant correction)
```bash
# Essayer 10 fois avec un mauvais mot de passe sur /accounts/login/
# → Doit être bloqué après 5 tentatives si django-axes est installé
```

---

## ✅ Checklist finale Simo

- [ ] SECRET_KEY déplacée dans `.env`
- [ ] DEBUG désactivé en prod + ALLOWED_HOSTS configuré
- [ ] Mots de passe sortis du README
- [ ] `django-axes` installé + testé (brute force bloqué)
- [ ] Validateur de fichiers image installé + testé
- [ ] Timeout de session configuré (2h)
- [ ] Content Security Policy (CSP) configurée
- [ ] En-têtes de sécurité HTTP ajoutés
- [ ] `python manage.py check --deploy` → 0 avertissements
- [ ] `bandit -r .` → 0 HIGH severity
- [ ] `safety check` → 0 vulnérabilités connues

---

## 📚 Ressources utiles

| Ressource | Lien |
|-----------|------|
| Django Security Guide | https://docs.djangoproject.com/en/4.2/topics/security/ |
| OWASP Top 10 | https://owasp.org/www-project-top-ten/ |
| django-axes docs | https://django-axes.readthedocs.io/ |
| django-csp docs | https://django-csp.readthedocs.io/ |
| Bandit | https://bandit.readthedocs.io/ |

---

*AlphaTech — Mission Simo — Avril 2026*
