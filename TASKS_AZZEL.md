# 🤖 Tâches pour Azzel — IA HuggingFace + Service Email

> Projet : AlphaTech RH — Django 4.2  
> Assigné à : **Azzel**  
> Priorité : Haute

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
Login gérant : `rh` / `rh1234`  
Login employé : `emp1` / `emp1234`

---

## 🎯 Ta mission : IA de décomposition de tâches + Email de validation

### Fonctionnement attendu (workflow complet)

```
Gérant assigne une tâche à un employé
        ↓
Employé clique "Demander un plan IA"
        ↓
L'IA (HuggingFace) décompose la tâche en roadmap (étapes numérotées)
        ↓
La roadmap est envoyée PAR EMAIL au gérant pour validation
        ↓
Gérant valide ou demande des modifications (avec commentaire)
        ↓
Si validée : l'employé voit sa roadmap et coche les étapes une par une
        ↓
Quand une étape est cochée → email au gérant "étape X terminée"
        ↓
Quand TOUTES les étapes sont terminées → gérant valide la tâche globale OU demande un changement sur une étape spécifique
```

---

## 📦 Étape 1 — Installer les dépendances

Ajouter dans `requirements.txt` :
```
requests==2.32.3
```

Installer :
```bash
pip install requests
```

> On utilisera l'**API HuggingFace Inference** (gratuite, pas besoin de GPU local).  
> Créer un compte sur https://huggingface.co et générer un token API gratuit.

---

## 📁 Étape 2 — Créer l'app Django `ai_assistant`

```bash
python manage.py startapp ai_assistant
```

Ajouter dans `alphatech/settings.py` :
```python
INSTALLED_APPS = [
    ...
    'ai_assistant',
]

# ── HuggingFace ───────────────────────────────────────────────────────────────
HUGGINGFACE_API_TOKEN = "hf_XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"  # Ton token HF

# ── Email (Gmail SMTP — le plus simple) ──────────────────────────────────────
EMAIL_BACKEND       = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST          = 'smtp.gmail.com'
EMAIL_PORT          = 587
EMAIL_USE_TLS       = True
EMAIL_HOST_USER     = 'alphatech.rh.notifications@gmail.com'   # Créer ce compte Gmail
EMAIL_HOST_PASSWORD = 'XXXXXXXXXXXX'  # Mot de passe d'application Gmail
DEFAULT_FROM_EMAIL  = 'AlphaTech RH <alphatech.rh.notifications@gmail.com>'
```

> 💡 **Mot de passe d'application Gmail** : Paramètres Gmail → Sécurité → Validation en 2 étapes → Mots de passe d'application

---

## 🗄 Étape 3 — Modèle `RoadmapIA` (`ai_assistant/models.py`)

```python
from django.db import models
from django.conf import settings
from tasks.models import Tache


class EtapeRoadmap(models.Model):
    """Une sous-étape générée par l'IA pour une tâche."""
    roadmap  = models.ForeignKey('RoadmapIA', on_delete=models.CASCADE, related_name='etapes')
    numero   = models.PositiveSmallIntegerField()
    titre    = models.CharField(max_length=300)
    detail   = models.TextField(blank=True)
    terminee = models.BooleanField(default=False)
    date_fin = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['numero']

    def __str__(self):
        return f"Étape {self.numero} — {self.titre}"


class RoadmapIA(models.Model):
    class Statut(models.TextChoices):
        EN_ATTENTE  = 'EN_ATTENTE',  'En attente de validation'
        VALIDEE     = 'VALIDEE',     'Validée par le gérant'
        REJETEE     = 'REJETEE',     'Rejetée / À modifier'
        TERMINEE    = 'TERMINEE',    'Tâche complète terminée'

    tache          = models.OneToOneField(Tache, on_delete=models.CASCADE, related_name='roadmap')
    genere_par     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                       null=True, related_name='roadmaps_generees')
    valide_par     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                       null=True, blank=True, related_name='roadmaps_validees')
    statut         = models.CharField(max_length=12, choices=Statut.choices, default=Statut.EN_ATTENTE)
    commentaire    = models.TextField(blank=True, help_text="Commentaire du gérant en cas de rejet")
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Roadmap IA — {self.tache.titre} [{self.statut}]"

    @property
    def progression(self):
        """Retourne le pourcentage de progression (0-100)."""
        total = self.etapes.count()
        if total == 0:
            return 0
        faites = self.etapes.filter(terminee=True).count()
        return int((faites / total) * 100)
```

Puis :
```bash
python manage.py makemigrations ai_assistant
python manage.py migrate
```

---

## 🤖 Étape 4 — Service HuggingFace (`ai_assistant/services.py`)

```python
import re
import requests
from django.conf import settings

# Modèle HuggingFace — gratuit et efficace pour le français
HF_MODEL = "mistralai/Mistral-7B-Instruct-v0.1"
HF_URL   = f"https://api-inference.huggingface.co/models/{HF_MODEL}"


def decomposer_tache_ia(titre: str, description: str, complexite: str) -> list[dict]:
    """
    Appelle l'API HuggingFace pour décomposer une tâche en étapes.
    Retourne une liste de dicts : [{"numero": 1, "titre": "...", "detail": "..."}, ...]
    """
    prompt = f"""<s>[INST] Tu es un assistant de gestion de projet. 
Décompose la tâche suivante en {_nb_etapes(complexite)} étapes claires et concrètes.

Tâche : {titre}
Description : {description or "Aucune description fournie."}
Complexité : {complexite}

Réponds UNIQUEMENT avec une liste numérotée, format :
1. [Titre de l'étape] : [Description courte de ce qu'il faut faire]
2. ...
[/INST]"""

    headers = {"Authorization": f"Bearer {settings.HUGGINGFACE_API_TOKEN}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 600,
            "temperature": 0.4,
            "return_full_text": False,
        }
    }

    try:
        resp = requests.post(HF_URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        texte = resp.json()[0]["generated_text"]
        return _parser_etapes(texte)
    except Exception as e:
        # Fallback si l'API est indisponible
        return _etapes_fallback(titre, complexite)


def _nb_etapes(complexite: str) -> int:
    return {"FAIBLE": 3, "MOYENNE": 5, "ELEVEE": 7}.get(complexite, 4)


def _parser_etapes(texte: str) -> list[dict]:
    """Parse la réponse texte de l'IA en liste d'étapes structurées."""
    etapes = []
    for ligne in texte.strip().split('\n'):
        match = re.match(r'^(\d+)\.\s+(.+?)(?:\s*:\s*(.+))?$', ligne.strip())
        if match:
            etapes.append({
                "numero": int(match.group(1)),
                "titre":  match.group(2).strip(),
                "detail": match.group(3).strip() if match.group(3) else "",
            })
    return etapes if etapes else _etapes_fallback("tâche", "FAIBLE")


def _etapes_fallback(titre: str, complexite: str) -> list[dict]:
    """Étapes génériques si l'API HuggingFace est indisponible."""
    base = [
        {"numero": 1, "titre": "Analyse et compréhension", "detail": f"Lire et comprendre les exigences de : {titre}"},
        {"numero": 2, "titre": "Planification", "detail": "Définir les ressources et le calendrier nécessaires"},
        {"numero": 3, "titre": "Réalisation", "detail": "Développer et implémenter la solution"},
        {"numero": 4, "titre": "Tests et vérification", "detail": "Tester et valider le travail réalisé"},
        {"numero": 5, "titre": "Livraison", "detail": "Remettre le livrable final au responsable"},
    ]
    n = _nb_etapes(complexite)
    return base[:n]
```

---

## 📧 Étape 5 — Service Email (`ai_assistant/emails.py`)

```python
from django.core.mail import send_mail
from django.conf import settings


def email_roadmap_validation(roadmap):
    """Envoie la roadmap au gérant pour validation."""
    etapes_txt = "\n".join(
        f"  {e.numero}. {e.titre}" + (f"\n     → {e.detail}" if e.detail else "")
        for e in roadmap.etapes.all()
    )
    gerants = _get_gerants_emails()
    send_mail(
        subject=f"[AlphaTech] Roadmap IA à valider — {roadmap.tache.titre}",
        message=f"""Bonjour,

L'employé {roadmap.genere_par.get_full_name()} a généré une roadmap IA pour la tâche :
« {roadmap.tache.titre} »

ÉTAPES PROPOSÉES PAR L'IA :
{etapes_txt}

→ Connectez-vous pour valider ou rejeter cette roadmap :
http://127.0.0.1:8000/ai/roadmap/{roadmap.pk}/

Cordialement,
AlphaTech RH
""",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=gerants,
        fail_silently=True,
    )


def email_etape_terminee(etape):
    """Notifie le gérant qu'une étape a été complétée."""
    roadmap = etape.roadmap
    progression = roadmap.progression
    gerants = _get_gerants_emails()
    send_mail(
        subject=f"[AlphaTech] Étape terminée ({progression}%) — {roadmap.tache.titre}",
        message=f"""Bonjour,

{roadmap.genere_par.get_full_name()} a terminé l'étape :
✅ Étape {etape.numero} : {etape.titre}

Progression globale : {progression}%

→ Voir la roadmap : http://127.0.0.1:8000/ai/roadmap/{roadmap.pk}/

Cordialement,
AlphaTech RH
""",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=gerants,
        fail_silently=True,
    )


def email_tache_complete(roadmap):
    """Notifie le gérant que toutes les étapes sont terminées."""
    gerants = _get_gerants_emails()
    send_mail(
        subject=f"[AlphaTech] ✅ Tâche COMPLÈTE — {roadmap.tache.titre}",
        message=f"""Bonjour,

Toutes les étapes de la tâche « {roadmap.tache.titre} » ont été complétées par {roadmap.genere_par.get_full_name()}.

→ Valider ou demander des modifications : http://127.0.0.1:8000/ai/roadmap/{roadmap.pk}/

Cordialement,
AlphaTech RH
""",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=gerants,
        fail_silently=True,
    )


def _get_gerants_emails():
    from accounts.models import Utilisateur
    return list(
        Utilisateur.objects.filter(role__in=['ADMIN', 'RH'], is_active=True)
        .values_list('email', flat=True)
    )
```

---

## 🌐 Étape 6 — Vues (`ai_assistant/views.py`)

```python
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from tasks.models import Tache
from .models import RoadmapIA, EtapeRoadmap
from .services import decomposer_tache_ia
from .emails import email_roadmap_validation, email_etape_terminee, email_tache_complete
import django.utils.timezone as tz


@login_required
def generer_roadmap(request, tache_pk):
    """L'employé génère une roadmap IA pour sa tâche."""
    tache = get_object_or_404(Tache, pk=tache_pk, assigne_a=request.user.employe)

    if hasattr(tache, 'roadmap'):
        messages.warning(request, "Une roadmap existe déjà pour cette tâche.")
        return redirect('ai:detail_roadmap', pk=tache.roadmap.pk)

    if request.method == 'POST':
        etapes_data = decomposer_tache_ia(tache.titre, tache.description, tache.complexite)
        roadmap = RoadmapIA.objects.create(tache=tache, genere_par=request.user)
        for e in etapes_data:
            EtapeRoadmap.objects.create(roadmap=roadmap, **e)
        email_roadmap_validation(roadmap)
        messages.success(request, "Roadmap générée et envoyée au gérant pour validation !")
        return redirect('ai:detail_roadmap', pk=roadmap.pk)

    return render(request, 'ai_assistant/generer.html', {'tache': tache})


@login_required
def detail_roadmap(request, pk):
    """Vue partagée employé + gérant."""
    roadmap = get_object_or_404(RoadmapIA, pk=pk)
    return render(request, 'ai_assistant/detail.html', {'roadmap': roadmap})


@login_required
def valider_roadmap(request, pk):
    """Gérant valide ou rejette la roadmap."""
    if not request.user.can_manage:
        messages.error(request, "Accès refusé.")
        return redirect('dashboard:index')
    roadmap = get_object_or_404(RoadmapIA, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'valider':
            roadmap.statut     = RoadmapIA.Statut.VALIDEE
            roadmap.valide_par = request.user
            roadmap.save()
            messages.success(request, "Roadmap validée ✅")
        elif action == 'rejeter':
            roadmap.statut      = RoadmapIA.Statut.REJETEE
            roadmap.commentaire = request.POST.get('commentaire', '')
            roadmap.valide_par  = request.user
            roadmap.save()
            messages.warning(request, "Roadmap rejetée avec commentaire.")
    return redirect('ai:detail_roadmap', pk=pk)


@login_required
def cocher_etape(request, etape_pk):
    """L'employé coche une étape comme terminée."""
    etape = get_object_or_404(EtapeRoadmap, pk=etape_pk,
                               roadmap__genere_par=request.user,
                               roadmap__statut=RoadmapIA.Statut.VALIDEE)
    etape.terminee = True
    etape.date_fin = tz.now()
    etape.save()
    email_etape_terminee(etape)

    # Si toutes les étapes sont terminées
    if not etape.roadmap.etapes.filter(terminee=False).exists():
        etape.roadmap.statut = RoadmapIA.Statut.TERMINEE
        etape.roadmap.save()
        email_tache_complete(etape.roadmap)
        messages.success(request, "🎉 Toutes les étapes terminées ! Le gérant va valider la tâche.")
    else:
        messages.success(request, f"Étape {etape.numero} marquée comme terminée ✅")

    return redirect('ai:detail_roadmap', pk=etape.roadmap.pk)
```

---

## 🔗 Étape 7 — URLs (`ai_assistant/urls.py`)

```python
from django.urls import path
from . import views

app_name = 'ai'

urlpatterns = [
    path('generer/<int:tache_pk>/', views.generer_roadmap,  name='generer'),
    path('roadmap/<int:pk>/',       views.detail_roadmap,   name='detail_roadmap'),
    path('roadmap/<int:pk>/valider/', views.valider_roadmap, name='valider'),
    path('etape/<int:etape_pk>/cocher/', views.cocher_etape, name='cocher_etape'),
]
```

Ajouter dans `alphatech/urls.py` :
```python
path('ai/', include('ai_assistant.urls')),
```

---

## 🎨 Étape 8 — Templates

Créer le dossier `ai_assistant/templates/ai_assistant/` avec deux fichiers :

### `generer.html`
Page simple avec un bouton "Générer ma roadmap IA" et les infos de la tâche.

### `detail.html`
Afficher :
- Le titre de la tâche
- Le statut de la roadmap (badge coloré)
- La liste des étapes avec cases à cocher (si roadmap validée + c'est l'employé)
- Boutons Valider / Rejeter (si gérant + statut EN_ATTENTE)
- Barre de progression

---

## ✅ Checklist finale

- [ ] Compte HuggingFace créé + token API généré
- [ ] Compte Gmail créé + mot de passe d'application activé
- [ ] `ai_assistant` app créée et ajoutée dans `INSTALLED_APPS`
- [ ] Modèles créés + migrations appliquées
- [ ] Service HuggingFace testé (tester avec `python manage.py shell`)
- [ ] Service Email testé
- [ ] Vues + URLs connectées
- [ ] Templates créés
- [ ] Bouton "Demander un plan IA" ajouté dans `tasks/templates/tasks/list.html`
- [ ] Testé de bout en bout avec emp1 + rh

---

*AlphaTech — Mission Azzel — Avril 2026*
