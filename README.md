# 🏢 AlphaTech — Système de Gestion RH

> Projet académique Django 4.2 — EMSI 2026  
> Gestion complète des employés, contrats, congés, salaires et tâches pour la société fictive **AlphaTech SARL**.

---

## 📋 Table des matières

1. [Lancer le projet](#-lancer-le-projet)
2. [Comptes de connexion](#-comptes-de-connexion)
3. [Architecture](#-architecture)
4. [Derniers changements](#-derniers-changements-session-avril-2026)
5. [Roadmap collaborateurs](#-roadmap-collaborateurs)

---

## 🚀 Lancer le projet

### Prérequis
- Python 3.9+
- Git

### Installation

```bash
# 1. Cloner le dépôt
git clone https://github.com/<votre-username>/alphatech-rh.git
cd alphatech-rh

# 2. Créer et activer l'environnement virtuel
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Appliquer les migrations
python manage.py migrate

# 5. Lancer le serveur
python manage.py runserver
```

👉 Ouvrir : **http://127.0.0.1:8000**

---

## 🔐 Comptes de connexion

| Rôle | Login | Mot de passe | Accès |
|------|-------|-------------|-------|
| 🔴 Administrateur | `admin` | `admin123` | Tout + `/admin/` |
| 🟠 Gestionnaire RH | `rh` | `rh1234` | Contrats, congés, tâches, salaires |
| 🟢 Employé | `emp1` | `emp1234` | Ses congés & tâches |
| 🟢 Employé | `emp2` | `emp2234` | Ses congés & tâches |
| 🟢 Employé | `emp3` | `emp3234` | Ses congés & tâches |

---

## 🏗 Architecture

```
alphatech/          ← settings, urls, wsgi
accounts/           ← modèle Utilisateur custom (Admin / RH / Employé)
employees/          ← Employé, Service, Poste
contracts/          ← Contrat + génération PDF (ReportLab)
leaves/             ← Demandes de congé
salaries/           ← Fiches de paie
tasks/              ← Tâches avec complexité
dashboard/          ← Vue d'accueil
```

### Stack technique
| Composant | Technologie |
|-----------|-------------|
| Back-end | Django 4.2 |
| Base de données | SQLite (dev) / MySQL (prod) |
| PDF | ReportLab 4.2 |
| Front-end | Bootstrap 5 + Bootstrap Icons |
| Python | 3.9 |

---

## ✅ Derniers changements (Session Avril 2026)

### 1. Congés selon l'ancienneté (`employees/models.py`, `leaves/`)

Les droits aux congés annuels sont maintenant calculés **automatiquement** selon l'ancienneté de l'employé, conformément au Code du Travail marocain :

| Ancienneté | Jours/an |
|-----------|---------|
| < 2 ans | **18 jours** |
| 2 – 5 ans | **22 jours** |
| > 5 ans | **26 jours** |

**Nouvelles propriétés sur `Employe` :**
```python
employe.anciennete               # → 3 (années)
employe.jours_conge_annuels      # → 22
employe.solde_conge_disponible() # → 18 (jours restants cette année)
```

**Validation dans le formulaire :** Si l'employé demande plus de jours que son solde disponible, un message d'erreur clair s'affiche avec le détail (ancienneté, droit total, jours demandés).

**Interface :** Une barre d'information affiche le solde en temps réel au-dessus du formulaire de congé.

---

### 2. Tâches : complexité + avertissement intelligent (`tasks/`)

**Nouveau champ `complexite` sur `Tache` :**

| Complexité | Tâches actives max recommandées |
|-----------|--------------------------------|
| FAIBLE | **4** |
| MOYENNE | **3** |
| ELEVEE | **2** |

**Comportement :**
- Le système **ne bloque plus** l'assignation — c'est le gérant qui décide
- Un **avertissement orange** apparaît **en temps réel** (JavaScript) dès que l'employé sélectionné dépasse la limite pour la complexité choisie
- Après sauvegarde, un **message d'avertissement** est affiché si la limite est dépassée
- Seules les tâches **actives** (CREEE / ASSIGNEE / EN_COURS) sont comptées — les tâches TERMINEE et ANNULEE sont ignorées

---

### 3. PDF de contrat (`contracts/`)

Génération d'un PDF complet et professionnel via **ReportLab** :

- **URL :** `/contracts/<id>/pdf/`
- **Bouton** "Télécharger PDF" dans la page de détail du contrat
- **Contenu du PDF (11 articles) :**
  - Parties (employeur + salarié avec toutes ses informations)
  - Fonctions & missions par poste
  - Durée, lieu, période d'essai (adapté CDI/CDD/Stage/Intérim)
  - Rémunération avec grille salariale
  - Horaires (44h/semaine — Code du Travail marocain)
  - Congés annuels avec les règles d'ancienneté inscrites dans le contrat
  - Avantages, obligations, confidentialité, rupture
  - Bloc de signatures

---

## 👥 Roadmap collaborateurs

Voir les fichiers dédiés :
- 📄 [`TASKS_AZZEL.md`](./TASKS_AZZEL.md) — IA HuggingFace + Service Email
- 📄 [`TASKS_SIMO.md`](./TASKS_SIMO.md) — Sécurité & audit

---

## 📁 URLs principales

| Page | URL |
|------|-----|
| Dashboard | `/dashboard/` |
| Employés | `/employees/` |
| Contrats | `/contracts/` |
| PDF d'un contrat | `/contracts/<id>/pdf/` |
| Congés | `/leaves/` |
| Tâches | `/tasks/` |
| Salaires | `/salaries/` |
| Admin Django | `/admin/` |

---

*Projet EMSI — AlphaTech SARL — 2026*
