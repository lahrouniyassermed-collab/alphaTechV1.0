#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Diagrammes UML - Alphatech Solutions - Gestion des Employes
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle
from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                 PageBreak, HRFlowable, Table, TableStyle)
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY


# =============================================================================
# PRIMITIVES DE DESSIN UML
# =============================================================================

def cls_box(ax, cx, cy, w, name, stereo=None,
            attrs=(), meths=(), hc='#1A237E', fs=8.5):
    """Dessine une boite de classe UML avec 3 compartiments."""
    AC = '#EDE7F6' if hc in ('#4A148C', '#6A1B9A') else '#E8EAF6'
    MC = '#F5F5F5'
    EC = '#283593'
    ROW = 0.23
    HH = 0.46 if stereo else 0.34
    AH = max(len(attrs), 1) * ROW + 0.14
    MH = max(len(meths), 1) * ROW + 0.14
    TH = HH + AH + MH
    lx = cx - w / 2
    ty = cy + TH / 2

    # En-tete
    ax.add_patch(FancyBboxPatch((lx, ty - HH), w, HH,
        boxstyle='square,pad=0', fc=hc, ec=EC, lw=1.8, zorder=3))
    if stereo:
        ax.text(cx, ty - HH/2 + 0.10, f'\u00ab{stereo}\u00bb',
                ha='center', va='center', fontsize=fs - 2,
                color='white', style='italic', zorder=4)
        ax.text(cx, ty - HH/2 - 0.09, name,
                ha='center', va='center', fontsize=fs,
                color='white', fontweight='bold', zorder=4)
    else:
        ax.text(cx, ty - HH/2, name,
                ha='center', va='center', fontsize=fs,
                color='white', fontweight='bold', zorder=4)

    # Attributs
    ay = ty - HH
    ax.add_patch(FancyBboxPatch((lx, ay - AH), w, AH,
        boxstyle='square,pad=0', fc=AC, ec=EC, lw=1.8, zorder=3))
    for i, a in enumerate(attrs):
        ax.text(lx + 0.07, ay - 0.10 - i * ROW, a,
                ha='left', va='center', fontsize=fs - 2,
                color='#1A1A1A', zorder=4)

    # Methodes
    my = ay - AH
    ax.add_patch(FancyBboxPatch((lx, my - MH), w, MH,
        boxstyle='square,pad=0', fc=MC, ec=EC, lw=1.8, zorder=3))
    for i, m in enumerate(meths):
        ax.text(lx + 0.07, my - 0.10 - i * ROW, m,
                ha='left', va='center', fontsize=fs - 2,
                color='#424242', zorder=4)

    by = my - MH
    rx = lx + w
    midy = (ty + by) / 2
    return dict(top=(cx, ty), bot=(cx, by),
                lft=(lx, midy), rgt=(rx, midy),
                tl=(lx, ty), tr=(rx, ty),
                bl=(lx, by), br=(rx, by))


def arr(ax, p1, p2, style='->', col='#333333', lw=1.6, lbl='', rad=0.0):
    ax.annotate('', xy=p2, xytext=p1,
                arrowprops=dict(arrowstyle=style, color=col, lw=lw,
                                connectionstyle=f'arc3,rad={rad}'))
    if lbl:
        mx = (p1[0] + p2[0]) / 2
        my = (p1[1] + p2[1]) / 2
        ax.text(mx + 0.04, my + 0.12, lbl, ha='center', va='center',
                fontsize=6.5, color='#444',
                bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.5), zorder=5)


def fig2buf(fig, dpi=140):
    """Convertit une figure matplotlib en buffer PNG avec ses dimensions."""
    buf = BytesIO()
    fig_w, fig_h = fig.get_size_inches()
    fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight', facecolor='white')
    buf.seek(0)
    plt.close(fig)
    buf._fig_w = fig_w
    buf._fig_h = fig_h
    return buf


# =============================================================================
# 1. DIAGRAMME DE CLASSES
# =============================================================================

def make_class_diagram():
    fig, ax = plt.subplots(figsize=(22, 18))
    ax.set_xlim(0, 22)
    ax.set_ylim(0, 18)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_facecolor('#F8F9FA')
    fig.patch.set_facecolor('#F8F9FA')

    ax.text(11, 17.5, 'Diagramme de Classes — Alphatech Solutions',
            ha='center', va='center', fontsize=15, fontweight='bold',
            color='#1A237E')
    ax.text(11, 17.0,
            'Systeme de Gestion des Employes  |  Architecture OO  |  Django/MySQL',
            ha='center', va='center', fontsize=9, color='#555')

    # ── Utilisateur (abstraite) ──────────────────────────────────────────
    U = cls_box(ax, 11, 15.5, 3.8, 'Utilisateur', stereo='abstract',
                attrs=['- id : int', '- nom : String', '- prenom : String',
                       '- email : String', '- motDePasse : String',
                       '- role : RoleEnum', '- dateCreation : DateTime',
                       '- actif : boolean'],
                meths=['+ seConnecter() : bool', '+ seDeconnecter() : void',
                       '+ modifierProfil() : void', '+ getPermissions() : List'],
                hc='#4A148C', fs=8)

    # ── Sous-classes ─────────────────────────────────────────────────────
    E = cls_box(ax, 4.0, 11.8, 3.8, 'Employe',
                attrs=['- matricule : String', '- dateNaissance : Date',
                       '- adresse : String', '- telephone : String',
                       '- dateEmbauche : Date', '- statut : StatutEnum',
                       '- photo : String'],
                meths=['+ getContrats() : List', '+ getConges() : List',
                       '+ getSalaires() : List', '+ getEvaluations() : List',
                       '+ getTaches() : List'],
                hc='#1A237E', fs=8)

    RH = cls_box(ax, 11, 11.8, 3.8, 'GestionnaireRH',
                 attrs=['- numeroRH : String', '- departement : String',
                        '- niveauHabilitation : int'],
                 meths=['+ validerConge(c:Conge) : void',
                        '+ genererBulletin(e:Employe) : Bulletin',
                        '+ evaluerEmploye(e:Employe) : Evaluation',
                        '+ affecterTache(t:Tache, e:Employe) : void',
                        '+ calculerSalaires(mois:int) : void'],
                 hc='#1B5E20', fs=8)

    ADM = cls_box(ax, 18, 11.8, 3.6, 'Administrateur',
                  attrs=['- niveau : int', '- ipAutorisees : List'],
                  meths=['+ gererUtilisateurs() : void',
                         '+ configurerSysteme() : void',
                         '+ genererRapport(type:String) : Rapport',
                         '+ consulterAudit() : List',
                         '+ exporterDonnees(fmt:String) : File'],
                  hc='#B71C1C', fs=8)

    # Heritage
    arr(ax, E['top'], U['bot'], style='-|>', col='#4A148C', lw=2.2)
    arr(ax, RH['top'], U['bot'], style='-|>', col='#4A148C', lw=2.2)
    arr(ax, ADM['top'], U['bot'], style='-|>', col='#4A148C', lw=2.2)

    # ── Service et Poste ─────────────────────────────────────────────────
    Sv = cls_box(ax, 1.8, 8.0, 2.9, 'Service',
                 attrs=['- id : int', '- nom : String',
                        '- description : String', '- responsable : String'],
                 meths=['+ getEmployes() : List', '+ getTaches() : List'],
                 hc='#004D40', fs=8)

    Po = cls_box(ax, 5.8, 8.0, 2.9, 'Poste',
                 attrs=['- id : int', '- titre : String',
                        '- grilleSalaire : double', '- description : String'],
                 meths=['+ getEmployes() : List'],
                 hc='#004D40', fs=8)

    arr(ax, E['bot'], Sv['top'], style='->', col='#004D40', lw=1.4,
        lbl='appartient\n0..*   1')
    arr(ax, E['bot'], Po['top'], style='->', col='#004D40', lw=1.4,
        lbl='occupe\n0..*   1')

    # ── Entites metier ───────────────────────────────────────────────────
    Co = cls_box(ax, 1.8, 3.8, 3.1, 'Contrat',
                 attrs=['- id : int', '- numero : String',
                        '- type : TypeContrat', '- dateDebut : Date',
                        '- dateFin : Date', '- salaire : double',
                        '- statut : StatutContrat'],
                 meths=['+ renouveler() : void', '+ resilier() : void',
                        '+ archiver() : void'],
                 hc='#E65100', fs=8)

    Cg = cls_box(ax, 6.0, 3.8, 3.1, 'Conge',
                 attrs=['- id : int', '- type : TypeConge',
                        '- dateDebut : Date', '- dateFin : Date',
                        '- nbJours : int', '- statut : StatutConge',
                        '- motif : String'],
                 meths=['+ soumettre() : void', '+ approuver() : void',
                        '+ refuser() : void', '+ annuler() : void'],
                 hc='#1565C0', fs=8)

    Ta = cls_box(ax, 10.2, 3.8, 3.1, 'Tache',
                 attrs=['- id : int', '- titre : String',
                        '- description : String', '- priorite : PrioriteEnum',
                        '- dateEcheance : Date', '- statut : StatutTache'],
                 meths=['+ assigner(e:Employe) : void',
                        '+ commencer() : void', '+ terminer() : void',
                        '+ evaluer(score:int) : void'],
                 hc='#004D40', fs=8)

    Sa = cls_box(ax, 14.4, 3.8, 3.2, 'Salaire',
                 attrs=['- id : int', '- mois : int', '- annee : int',
                        '- salaireBrut : double', '- primes : double',
                        '- deductions : double', '- salaireNet : double'],
                 meths=['+ calculer() : void',
                        '+ genererBulletin() : Bulletin',
                        '+ archiver() : void'],
                 hc='#880E4F', fs=8)

    Ev = cls_box(ax, 18.8, 3.8, 3.0, 'Evaluation',
                 attrs=['- id : int', '- periode : String',
                        '- score : double', '- commentaire : String',
                        '- date : Date', '- objectifsAtteints : int'],
                 meths=['+ soumettre() : void', '+ valider() : void',
                        '+ genererRapport() : Rapport'],
                 hc='#37474F', fs=8)

    # Associations Employe -> entites metier
    arr(ax, (3.2, E['bot'][1]), Co['top'], style='->', col='#E65100', lw=1.3, lbl='1  0..*')
    arr(ax, (3.8, E['bot'][1]), Cg['top'], style='->', col='#1565C0', lw=1.3, lbl='1  0..*')
    arr(ax, (4.2, E['bot'][1]), Ta['top'], style='->', col='#004D40', lw=1.3, lbl='1  0..*')
    arr(ax, (4.6, E['bot'][1]), Sa['top'], style='->', col='#880E4F', lw=1.3, lbl='1  0..*')
    arr(ax, (5.2, E['bot'][1]), Ev['top'], style='->', col='#37474F', lw=1.3, lbl='1  0..*')

    # AuditLog
    Au = cls_box(ax, 11, 0.9, 3.4, 'AuditLog',
                 attrs=['- id : int', '- dateAction : DateTime',
                        '- action : String', '- details : String',
                        '- utilisateurId : int', '- ipAdresse : String'],
                 meths=['+ enregistrer() : void', '+ consulter() : List'],
                 hc='#4E342E', fs=8)

    arr(ax, U['bot'], (11, Au['top'][1] + 0.2),
        style='->', col='#4E342E', lw=1.3, lbl='genere\n(tracabilite)')

    # Legende
    lx, ly = 15.5, 8.8
    ax.add_patch(FancyBboxPatch((lx - 0.2, ly - 1.2), 6.5, 1.6,
        boxstyle='round,pad=0.1', fc='#FFFDE7', ec='#F9A825', lw=1.5, zorder=2))
    ax.text(lx + 3.0, ly + 0.2, 'LEGENDE', ha='center', fontsize=9,
            fontweight='bold', color='#333')
    legend_items = [
        ('#4A148C', '-|>  Heritage (generalisation)'),
        ('#2E7D32', '->   Association (direction)'),
        ('#E65100', '->   Composition 1..N'),
    ]
    for i, (c, txt) in enumerate(legend_items):
        yy = ly - 0.15 - i * 0.35
        ax.plot([lx, lx + 0.5], [yy, yy], color=c, lw=2.2)
        ax.text(lx + 0.65, yy, txt, va='center', fontsize=7.5, color='#333')

    return fig2buf(fig)


# =============================================================================
# 2. DIAGRAMMES DE SEQUENCE
# =============================================================================

def make_seq_conge():
    """SD1 : Demande et validation d un conge"""
    fig, ax = plt.subplots(figsize=(15, 11))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 11)
    ax.axis('off')
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('#FAFAFA')

    ax.text(7.5, 10.6, 'Diagramme de Sequence — Processus de Demande de Conge',
            ha='center', va='center', fontsize=13, fontweight='bold', color='#1A237E')

    actors = [(2.0, 'Employe', '#1A237E'),
              (5.5, ':SystemeRH', '#1B5E20'),
              (9.5, ':GestionnaireRH', '#E65100'),
              (13.5, ':NotifService', '#880E4F')]

    for x, name, hc in actors:
        ax.add_patch(FancyBboxPatch((x - 1.0, 9.3), 2.0, 0.70,
            boxstyle='round,pad=0.06', fc=hc, ec='white', lw=1.5, zorder=3))
        ax.text(x, 9.65, name, ha='center', va='center',
                fontsize=9, fontweight='bold', color='white', zorder=4)
        ax.plot([x, x], [0.4, 9.3], color='#AAAAAA', lw=1.2, linestyle='--', zorder=1)

    def bar(x, y_top, y_bot, col='#BBDEFB'):
        ax.add_patch(FancyBboxPatch((x - 0.12, y_bot), 0.24, y_top - y_bot,
            boxstyle='square,pad=0', fc=col, ec='#1A237E', lw=0.8, zorder=2))

    bar(2.0, 9.3, 0.5)
    bar(5.5, 8.6, 0.5, '#C8E6C9')
    bar(9.5, 7.0, 4.2, '#FFE0B2')
    bar(13.5, 6.2, 4.6, '#F8BBD0')

    def msg(y, x1, x2, lbl, dsh=False, ret=False):
        col = '#666' if dsh else '#111'
        sty = '--' if dsh else '-'
        hw = '<-' if ret else '->'
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle=hw, color=col, lw=1.4,
                                    linestyle=sty))
        lx2 = (x1 + x2) / 2
        fc = '#E3F2FD' if not dsh else '#F5F5F5'
        ax.text(lx2, y + 0.14, lbl, ha='center', va='bottom',
                fontsize=8, color='#1A237E' if not dsh else '#555',
                bbox=dict(fc=fc, ec='none', alpha=0.9, pad=1.5), zorder=5)

    msg(8.5, 2.0, 5.5,  '1: soumettreDemande(type, dateDebut, dateFin)')
    msg(7.8, 5.5, 2.0,  '2: confirmerReception(idDemande)', dsh=True, ret=True)
    msg(7.1, 5.5, 9.5,  '3: notifierGestionnaire(demande)')
    msg(6.4, 9.5, 5.5,  '4: consulterDroitsConge(employe.id)', dsh=True, ret=True)
    msg(5.7, 9.5, 13.5, '5: envoyerNotification(message, destinataire)')
    msg(5.0, 13.5, 9.5, '6: accuserReception()', dsh=True, ret=True)
    msg(4.2, 9.5, 5.5,  '7: enregistrerDecision(statut, motif)')
    msg(3.5, 5.5, 2.0,  '8: notifierDecision(statut)', dsh=True, ret=True)
    msg(2.8, 5.5, 13.5, '9: envoyerEmail(employe, decision)')
    msg(2.1, 13.5, 5.5, '10: emailEnvoye(confirmRef)', dsh=True, ret=True)

    # Bloc alt
    ax.add_patch(FancyBboxPatch((8.4, 3.8), 5.5, 1.8,
        boxstyle='square,pad=0', fc='#FFF8E1', ec='#FF8F00', lw=1.6,
        linestyle='--', zorder=1))
    ax.text(8.5, 5.5, 'alt  [approuve] / [refuse]',
            fontsize=8, color='#E65100', fontweight='bold')

    # Note
    ax.add_patch(FancyBboxPatch((0.2, 7.5), 1.5, 1.2,
        boxstyle='round,pad=0.1', fc='#FFFDE7', ec='#F9A825', lw=1, zorder=2))
    ax.text(0.95, 8.1, 'Verification\ndes droits\nacquis',
            ha='center', va='center', fontsize=7, color='#555')
    ax.plot([1.7, 2.0], [8.5, 8.5], 'k--', lw=0.8)

    return fig2buf(fig)


def make_seq_salaire():
    """SD2 : Calcul mensuel des salaires"""
    fig, ax = plt.subplots(figsize=(15, 11))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 11)
    ax.axis('off')
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('#FAFAFA')

    ax.text(7.5, 10.6, 'Diagramme de Sequence — Calcul et Generation des Bulletins de Salaire',
            ha='center', va='center', fontsize=13, fontweight='bold', color='#1A237E')

    actors = [(1.8, 'GestionnaireRH', '#1B5E20'),
              (5.2, ':SystemeRH', '#1A237E'),
              (9.2, ':ModuleParaie', '#880E4F'),
              (13.2, ':PDFService', '#E65100')]

    for x, name, hc in actors:
        ax.add_patch(FancyBboxPatch((x - 1.0, 9.3), 2.0, 0.70,
            boxstyle='round,pad=0.06', fc=hc, ec='white', lw=1.5, zorder=3))
        ax.text(x, 9.65, name, ha='center', va='center',
                fontsize=9, fontweight='bold', color='white', zorder=4)
        ax.plot([x, x], [0.4, 9.3], color='#AAAAAA', lw=1.2, linestyle='--', zorder=1)

    def bar(x, y_top, y_bot, col='#BBDEFB'):
        ax.add_patch(FancyBboxPatch((x - 0.12, y_bot), 0.24, y_top - y_bot,
            boxstyle='square,pad=0', fc=col, ec='#1A237E', lw=0.8, zorder=2))

    bar(1.8, 9.3, 0.5)
    bar(5.2, 8.6, 0.5, '#C8E6C9')
    bar(9.2, 7.7, 0.6, '#F3E5F5')
    bar(13.2, 5.9, 3.5, '#FFCCBC')

    def msg(y, x1, x2, lbl, dsh=False, ret=False):
        col = '#666' if dsh else '#111'
        sty = '--' if dsh else '-'
        hw = '<-' if ret else '->'
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle=hw, color=col, lw=1.4,
                                    linestyle=sty))
        ax.text((x1 + x2) / 2, y + 0.14, lbl, ha='center', va='bottom',
                fontsize=8, color='#1A237E' if not dsh else '#555',
                bbox=dict(fc='#E3F2FD' if not dsh else '#F5F5F5',
                          ec='none', alpha=0.9, pad=1.5), zorder=5)

    msg(8.5, 1.8, 5.2, '1: lancerCalculSalaires(mois, annee)')
    msg(7.8, 5.2, 9.2, '2: chargerEmployesActifs()')
    msg(7.1, 9.2, 5.2, '3: listeEmployes [E1..En]', dsh=True, ret=True)
    msg(6.4, 5.2, 9.2, '4: calculerSalaireNet(employe)')
    msg(5.7, 9.2, 5.2, '5: salaireCalcule(brut, primes, deductions)', dsh=True, ret=True)
    msg(5.0, 5.2, 9.2, '6: sauvegarderSalaire(salaireObj)')
    msg(4.3, 5.2, 13.2, '7: genererBulletin(employe, salaire)')
    msg(3.6, 13.2, 5.2, '8: bulletinPDF(cheminFichier)', dsh=True, ret=True)
    msg(2.8, 9.2, 5.2, '9: confirmerArchivage()', dsh=True, ret=True)
    msg(2.1, 5.2, 1.8, '10: rapportComplet(masseSalariale, stats)', dsh=True, ret=True)

    # Bloc loop
    ax.add_patch(FancyBboxPatch((4.0, 4.4), 9.8, 3.3,
        boxstyle='square,pad=0', fc='#F3E5F5', ec='#880E4F', lw=1.6,
        linestyle='--', zorder=1))
    ax.text(4.1, 7.6, 'loop  [pour chaque employe actif  |  n iterations]',
            fontsize=8, color='#880E4F', fontweight='bold')

    return fig2buf(fig)


# =============================================================================
# 3. DIAGRAMMES D'ETAT-TRANSITION
# =============================================================================

def draw_state(ax, cx, cy, lbl, w=2.4, h=0.65, col='#1A237E'):
    ax.add_patch(FancyBboxPatch((cx - w/2, cy - h/2), w, h,
        boxstyle='round,pad=0.12', fc=col, ec='#0D47A1', lw=2.0, zorder=3))
    ax.text(cx, cy, lbl, ha='center', va='center',
            fontsize=9, color='white', fontweight='bold', zorder=4)


def draw_init(ax, cx, cy, r=0.18):
    ax.add_patch(Circle((cx, cy), r, fc='#1A1A1A', ec='#1A1A1A', zorder=4))


def draw_end(ax, cx, cy, r=0.18):
    ax.add_patch(Circle((cx, cy), r + 0.10, fc='white', ec='#1A1A1A', lw=2.5, zorder=3))
    ax.add_patch(Circle((cx, cy), r, fc='#1A1A1A', ec='none', zorder=4))


def tr(ax, p1, p2, lbl='', col='#333333', rad=0.0):
    ax.annotate('', xy=p2, xytext=p1,
                arrowprops=dict(arrowstyle='->', color=col, lw=1.7,
                                connectionstyle=f'arc3,rad={rad}'))
    if lbl:
        mx = (p1[0] + p2[0]) / 2 + (0.2 if rad > 0 else (-0.2 if rad < 0 else 0))
        my = (p1[1] + p2[1]) / 2 + 0.17
        ax.text(mx, my, lbl, ha='center', va='center', fontsize=7.5, color='#222',
                bbox=dict(fc='#FFFDE7', ec='#F9A825', pad=2.5, lw=1.2), zorder=5)


def make_state_contrat():
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('#FAFAFA')

    ax.text(7, 9.6, "Diagramme d'Etat-Transition — Cycle de Vie du Contrat de Travail",
            ha='center', va='center', fontsize=13, fontweight='bold', color='#1A237E')

    draw_init(ax, 1.0, 8.0)
    draw_state(ax, 3.2, 8.0, 'BROUILLON', col='#607D8B')
    draw_state(ax, 7.0, 8.0, "EN ATTENTE\nSIGNATURE", w=2.8, h=0.80, col='#F57F17')
    draw_state(ax, 11.5, 8.0, 'ACTIF', w=2.2, col='#2E7D32')
    draw_state(ax, 11.5, 5.5, 'SUSPENDU', col='#E65100')
    draw_state(ax, 7.0, 5.5, 'RESILIE', col='#C62828')
    draw_state(ax, 3.2, 5.5, 'EXPIRE', col='#6A1B9A')
    draw_state(ax, 7.0, 2.5, 'ARCHIVE', col='#4E342E')
    draw_end(ax, 7.0, 0.7)

    tr(ax, (1.18, 8.0), (2.2, 8.0))
    tr(ax, (4.4, 8.0), (5.6, 8.0), 'soumettre()\n[valide RH]', col='#1B5E20')
    tr(ax, (8.4, 8.0), (10.4, 8.0), 'signer()\n[signature obtenue]', col='#1B5E20')

    tr(ax, (11.5, 7.68), (11.5, 5.83), 'suspendre()\n[motif disciplinaire]', col='#E65100')
    tr(ax, (12.2, 5.5), (12.2, 7.68), 'reprendre()\n[fin suspension]', col='#2E7D32', rad=0.35)

    tr(ax, (10.4, 8.0), (8.4, 8.0), 'annuler()\n[avant signature]', col='#C62828', rad=-0.25)
    tr(ax, (10.7, 7.68), (8.0, 5.83), 'expirer()\n[dateFin atteinte]', col='#6A1B9A', rad=0.15)
    tr(ax, (10.5, 5.5), (8.2, 5.5), 'resilier()\n[decision RH]', col='#C62828')

    tr(ax, (7.0, 5.18), (7.0, 2.83), 'archiver()', col='#4E342E')
    tr(ax, (5.5, 5.5), (7.0 - 1.2, 2.83), 'archiver()', col='#4E342E')
    tr(ax, (4.0, 5.5), (7.0 - 1.4, 2.83), 'archiver()', col='#4E342E', rad=0.15)

    tr(ax, (7.0, 2.18), (7.0, 0.90))

    # Notes
    for nx, ny, txt in [(0.3, 3.5, 'Conservation\nlegale obligatoire\n(archives)'),
                        (11.8, 3.2, 'ACTIF: employe\noperationnel\npaie en cours')]:
        ax.add_patch(FancyBboxPatch((nx, ny - 0.5), 2.3, 1.0,
            boxstyle='round,pad=0.08', fc='#FFFDE7', ec='#F9A825', lw=1.2, zorder=2))
        ax.text(nx + 1.15, ny, txt, ha='center', va='center',
                fontsize=7, color='#555')

    return fig2buf(fig)


def make_state_conge():
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('#FAFAFA')

    ax.text(7, 9.6, "Diagramme d'Etat-Transition — Demande de Conge",
            ha='center', va='center', fontsize=13, fontweight='bold', color='#1A237E')

    draw_init(ax, 0.7, 8.0)
    draw_state(ax, 2.8, 8.0, 'BROUILLON', w=2.2, col='#607D8B')
    draw_state(ax, 6.2, 8.0, 'SOUMISE', w=2.2, col='#1565C0')
    draw_state(ax, 10.2, 8.0, "EN COURS\nD'EXAMEN", w=2.6, h=0.80, col='#F57F17')
    draw_state(ax, 6.2, 5.3, 'APPROUVEE', w=2.3, col='#2E7D32')
    draw_state(ax, 10.5, 5.3, 'REFUSEE', w=2.2, col='#C62828')
    draw_state(ax, 6.2, 2.8, 'EN COURS', w=2.2, col='#4A148C')
    draw_state(ax, 6.2, 0.7, 'TERMINEE', w=2.2, col='#4E342E')
    draw_end(ax, 11.5, 0.7)

    tr(ax, (0.88, 8.0), (1.7, 8.0))
    tr(ax, (3.9, 8.0), (5.1, 8.0), 'soumettre()\n[droits suffisants]')
    tr(ax, (7.3, 8.0), (8.9, 8.0), 'priseEnCharge()')
    tr(ax, (9.1, 7.65), (7.4, 5.63), 'approuver()', col='#2E7D32')
    tr(ax, (10.5, 7.62), (10.5, 5.63), 'refuser()\n[motif requis]', col='#C62828')
    tr(ax, (6.2, 5.0), (6.2, 3.13), 'demarrer()\n[dateDebut atteinte]')
    tr(ax, (6.2, 2.47), (6.2, 1.03), 'terminer()\n[dateFin atteinte]')
    tr(ax, (7.3, 0.7), (11.3, 0.7), 'cloturer()', col='#4E342E')
    tr(ax, (10.5, 4.98), (11.0, 0.88), 'cloturer()', col='#666', rad=0.3)

    # Annulation
    tr(ax, (5.1, 8.0), (3.9, 8.0), 'annuler()', col='#C62828', rad=-0.30)
    tr(ax, (5.1, 5.3), (3.9, 7.65), 'annuler()\n[avant dateDebut]', col='#C62828', rad=0.30)

    ax.add_patch(FancyBboxPatch((0.3, 2.0), 2.8, 1.4,
        boxstyle='round,pad=0.08', fc='#FFFDE7', ec='#F9A825', lw=1.2))
    ax.text(1.7, 2.7, 'Droits restitues\nsi annulation\napres approbation',
            ha='center', va='center', fontsize=7, color='#555')

    return fig2buf(fig)


def make_state_employe():
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.axis('off')
    ax.set_facecolor('#FAFAFA')
    fig.patch.set_facecolor('#FAFAFA')

    ax.text(7, 9.6, "Diagramme d'Etat-Transition — Cycle de Vie de l'Employe",
            ha='center', va='center', fontsize=13, fontweight='bold', color='#1A237E')

    draw_init(ax, 0.7, 8.5)
    draw_state(ax, 2.6, 8.5, 'CANDIDAT', w=2.1, col='#607D8B')
    draw_state(ax, 6.0, 8.5, "PERIODE\nD'ESSAI", w=2.2, h=0.80, col='#F57F17')
    draw_state(ax, 10.0, 8.5, 'ACTIF', w=2.0, col='#2E7D32')
    draw_state(ax, 10.0, 6.0, 'EN CONGE', w=2.0, col='#1565C0')
    draw_state(ax, 6.8, 6.0, 'SUSPENDU', w=2.2, col='#E65100')
    draw_state(ax, 3.2, 6.0, 'EN FORMATION', w=2.6, col='#880E4F')
    draw_state(ax, 3.0, 3.3, 'LICENCIE', w=2.2, col='#C62828')
    draw_state(ax, 7.0, 3.3, 'DEMISSIONNAIRE', w=2.6, col='#B71C1C')
    draw_state(ax, 11.2, 3.3, 'RETRAITE', w=2.2, col='#4E342E')
    draw_end(ax, 7.0, 1.0)

    tr(ax, (0.88, 8.5), (1.55, 8.5))
    tr(ax, (3.65, 8.5), (4.9, 8.5), 'recruter()\n[selectionne]', col='#1B5E20')
    tr(ax, (7.1, 8.5), (9.0, 8.5), 'confirmer()\n[essai valide]', col='#1B5E20')
    tr(ax, (7.1, 8.15), (3.65, 8.15), 'rejeter()', col='#C62828', rad=-0.15)

    tr(ax, (10.0, 8.18), (10.0, 6.33), 'prendreCong()', col='#1565C0')
    tr(ax, (10.7, 6.0), (10.7, 8.18), 'reprendrePoste()', col='#2E7D32', rad=0.35)

    tr(ax, (9.0, 8.5), (7.9, 6.33), 'suspendre()\n[faute]', col='#E65100', rad=0.1)
    tr(ax, (7.9, 6.33), (9.0, 8.5), 'lever()\n[fin sanction]', col='#2E7D32', rad=0.1)

    tr(ax, (9.0, 8.5), (4.5, 6.33), 'envoyerFormation()', col='#880E4F', rad=0.1)
    tr(ax, (4.5, 6.33), (9.0, 8.5), 'finFormation()', col='#2E7D32', rad=-0.05)

    tr(ax, (6.8, 5.68), (4.0, 3.63), 'licencier()', col='#C62828')
    tr(ax, (9.0, 8.18), (8.1, 3.63), 'demissionner()', col='#B71C1C', rad=0.1)
    tr(ax, (10.0, 5.68), (11.2, 3.63), 'partirRetraite()', col='#4E342E')

    tr(ax, (4.1, 3.3), (6.3, 1.18), 'cloturer()', col='#555')
    tr(ax, (7.0, 2.98), (7.0, 1.18), 'cloturer()', col='#555')
    tr(ax, (10.1, 3.3), (7.7, 1.18), 'cloturer()', col='#555')

    ax.add_patch(FancyBboxPatch((0.3, 1.0), 2.5, 1.5,
        boxstyle='round,pad=0.08', fc='#FFFDE7', ec='#F9A825', lw=1.2))
    ax.text(1.55, 1.75, 'Archivage legal\ndes donnees RH\nobligatoire',
            ha='center', va='center', fontsize=7, color='#555')

    return fig2buf(fig)


# =============================================================================
# 4. ASSEMBLAGE DU PDF
# =============================================================================

def build_pdf(output_path):
    doc = SimpleDocTemplate(output_path, pagesize=A4,
                             leftMargin=1.5*cm, rightMargin=1.5*cm,
                             topMargin=1.5*cm, bottomMargin=1.5*cm)

    styles = getSampleStyleSheet()

    def sty(name, **kw):
        return ParagraphStyle(name, parent=styles['Normal'], **kw)

    TITLE   = sty('T',  fontSize=22, alignment=TA_CENTER,
                  textColor=colors.HexColor('#1A237E'), spaceAfter=8, fontName='Helvetica-Bold')
    SUB     = sty('S',  fontSize=14, alignment=TA_CENTER,
                  textColor=colors.HexColor('#283593'), spaceAfter=6)
    H1      = sty('H1', fontSize=14, fontName='Helvetica-Bold',
                  textColor=colors.HexColor('#1A237E'), spaceBefore=10, spaceAfter=4)
    H2      = sty('H2', fontSize=11, fontName='Helvetica-Bold',
                  textColor=colors.HexColor('#1B5E20'), spaceBefore=6, spaceAfter=3)
    BODY    = sty('B',  fontSize=10, leading=15, alignment=TA_JUSTIFY,
                  textColor=colors.HexColor('#212121'))
    CAPTION = sty('C',  fontSize=9, alignment=TA_CENTER, leading=12,
                  textColor=colors.HexColor('#555555'))

    def hr():
        return HRFlowable(width='100%', thickness=1.5,
                          color=colors.HexColor('#1A237E'),
                          spaceAfter=8, spaceBefore=4)

    def embed(buf, w=16.5):
        w_pts = w * cm
        ratio = getattr(buf, '_fig_h', 1) / getattr(buf, '_fig_w', 1.5)
        h_pts = w_pts * ratio
        return Image(buf, width=w_pts, height=h_pts)

    S = []   # story

    # ── PAGE DE COUVERTURE ────────────────────────────────────────────────
    S += [Spacer(1, 2.5*cm),
          Paragraph('ALPHATECH SOLUTIONS', TITLE),
          Paragraph('Systeme de Gestion des Employes', SUB),
          Spacer(1, 0.4*cm), hr(), Spacer(1, 0.3*cm),
          Paragraph('Diagrammes UML de Conception Orientee Objet',
                    sty('s2', fontSize=15, alignment=TA_CENTER,
                        textColor=colors.HexColor('#1B5E20'))),
          Spacer(1, 0.8*cm)]

    meta = [['Projet',       'Alphatech Solutions — Gestion des Employes'],
            ['Reference',    'EMSI INNOVATION'],
            ['Conception',   'Niveau expert — Patterns OO, SOLID, Django MVC'],
            ['Date',         '19 Avril 2026'],
            ['Stack',        'Python 3 · Django · MySQL · ReportLab · Matplotlib']]
    t = Table(meta, colWidths=[4*cm, 12*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#E8EAF6')),
        ('FONTNAME',   (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE',   (0,0), (-1,-1), 10),
        ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#BDBDBD')),
        ('PADDING',    (0,0), (-1,-1), 8),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,0), (-1,-1),
         [colors.HexColor('#F5F5F5'), colors.white]),
    ]))
    S += [t, Spacer(1, 1*cm)]

    toc = [['#', 'Diagramme', 'Type', 'Description'],
           ['1', 'Diagramme de Classes', 'Statique',
            'Structure: classes, attributs, relations, heritage'],
           ['2', 'Sequence — Conge', 'Dynamique',
            'Flux de traitement d\'une demande de conge'],
           ['3', 'Sequence — Salaire', 'Dynamique',
            'Processus mensuel de calcul des salaires'],
           ['4', 'Etat — Contrat', 'Comportemental',
            'Cycle de vie d\'un contrat de travail'],
           ['5', 'Etat — Conge', 'Comportemental',
            'Cycle de vie d\'une demande de conge'],
           ['6', 'Etat — Employe', 'Comportemental',
            'Cycle de vie complet d\'un employe']]
    tbl = Table(toc, colWidths=[0.8*cm, 4.5*cm, 3*cm, 7.7*cm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',     (0,0), (-1,0), colors.HexColor('#1A237E')),
        ('TEXTCOLOR',      (0,0), (-1,0), colors.white),
        ('FONTNAME',       (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',       (0,0), (-1,-1), 9),
        ('GRID',           (0,0), (-1,-1), 0.5, colors.HexColor('#BDBDBD')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1),
         [colors.white, colors.HexColor('#F5F5F5')]),
        ('PADDING',        (0,0), (-1,-1), 6),
        ('ALIGN',          (0,0), (0,-1), 'CENTER'),
        ('VALIGN',         (0,0), (-1,-1), 'MIDDLE'),
    ]))
    S += [Paragraph('Table des Matieres', H1), tbl, PageBreak()]

    # ── 1. DIAGRAMME DE CLASSES ───────────────────────────────────────────
    S += [Paragraph('1.  Diagramme de Classes', H1), hr(),
          Paragraph(
              '<b>Vue d\'ensemble :</b> Ce diagramme represente la <b>structure statique</b> '
              'complete du systeme. Il identifie 11 classes metier regroupant '
              'l\'ensemble des fonctionnalites du cahier des charges : gestion des employes, '
              'contrats, conges, salaires, taches et evaluations.',
              BODY), Spacer(1, 0.2*cm),
          Paragraph('Analyse des classes et relations :', H2)]

    cls_notes = [
        ('<b>Utilisateur (abstraite)</b> — Racine de la hierarchie d\'heritage. '
         'Applique le <i>Principe de Responsabilite Unique</i> (SRP) en centralisant '
         'l\'authentification. Les trois sous-classes (Employe, GestionnaireRH, '
         'Administrateur) respectent le <i>Principe de Substitution de Liskov</i>.'),
        ('<b>Employe</b> — Entite centrale du systeme. Aggrege par association '
         '(multiplicite 1..*) les entites Contrat, Conge, Tache, Salaire et Evaluation, '
         'modelisant ainsi l\'historique complet d\'un employe tout au long de son cycle de vie.'),
        ('<b>GestionnaireRH</b> — Acteur de supervision. Ses methodes orchestrent '
         'les processus critiques : validation des conges, generation des bulletins '
         'de paie, conduite des evaluations de performance.'),
        ('<b>Administrateur</b> — Role systemique. Gere les utilisateurs, configure '
         'les droits d\'acces et genere les rapports strategiques (masse salariale, '
         'taux de rotation, tableau de bord RH).'),
        ('<b>AuditLog</b> — Repond a l\'exigence de <i>tracabilite</i>. Chaque action '
         'sur le systeme genere une entree immuable (date, action, utilisateur, IP). '
         'Indispensable pour la conformite RGPD et les audits internes.'),
    ]
    for n in cls_notes:
        S += [Paragraph(f'&bull; {n}', BODY), Spacer(1, 0.1*cm)]

    S += [Spacer(1, 0.3*cm), embed(make_class_diagram(), w=17),
          Paragraph('Figure 1 — Diagramme de Classes UML complet — Alphatech Solutions', CAPTION),
          PageBreak()]

    # ── 2. SEQUENCE — CONGE ───────────────────────────────────────────────
    S += [Paragraph('2.  Diagramme de Sequence — Demande de Conge', H1), hr(),
          Paragraph(
              '<b>Contexte :</b> Ce diagramme modelise le flux temporel d\'une '
              'demande de conge depuis la soumission par l\'employe jusqu\'a la '
              'notification de la decision finale. Quatre objets participants '
              'collaborent : l\'Employe, le SystemeRH, le GestionnaireRH et le '
              'service de notification.',
              BODY), Spacer(1, 0.2*cm),
          Paragraph('Analyse des messages cles :', H2)]

    seq1_notes = [
        ('<b>Message 1 — soumettreDemande()</b> : L\'employe fournit le type de conge '
         '(annuel, maladie, exceptionnel) et les dates. Le systeme verifie '
         'automatiquement les droits acquis avant de confirmer la reception.'),
        ('<b>Message 3 — notifierGestionnaire()</b> : Notification asynchrone pour '
         'ne pas bloquer l\'interface de l\'employe. Respecte le pattern <i>Observer</i>.'),
        ('<b>Bloc ALT</b> : Represente la decision binaire du gestionnaire RH — '
         'approbation ou refus (avec motif obligatoire). Dans les deux cas, '
         'l\'employe est notifie par email.'),
        ('<b>Message 10</b> : Accuse de reception du service de notification, '
         'permettant la tracabilite des communications et la relance automatique '
         'en cas d\'echec d\'envoi.'),
    ]
    for n in seq1_notes:
        S += [Paragraph(f'&bull; {n}', BODY), Spacer(1, 0.1*cm)]

    S += [Spacer(1, 0.3*cm), embed(make_seq_conge(), w=16),
          Paragraph('Figure 2 — Diagramme de Sequence : Processus de demande et validation de conge', CAPTION),
          PageBreak()]

    # ── 3. SEQUENCE — SALAIRE ─────────────────────────────────────────────
    S += [Paragraph('3.  Diagramme de Sequence — Calcul de Salaire', H1), hr(),
          Paragraph(
              '<b>Contexte :</b> Ce diagramme illustre le processus mensuel de '
              'calcul des salaires declenche par le Gestionnaire RH. Il met en '
              'evidence le bloc <i>loop</i> iteratif sur chaque employe actif et '
              'la delegation au service PDF (ReportLab) pour la generation des '
              'bulletins de paie conformes.',
              BODY), Spacer(1, 0.2*cm),
          Paragraph('Analyse du flux :', H2)]

    seq2_notes = [
        ('<b>Message 2 — chargerEmployesActifs()</b> : Requete Django ORM filtrant '
         'les employes en statut ACTIF ou EN CONGE (les conges payes n\'interrompent '
         'pas le calcul de salaire).'),
        ('<b>Bloc LOOP</b> : Iteration sur chaque employe. La formule appliquee est : '
         '<i>Salaire Net = Salaire Brut + Primes - Deductions - Cotisations sociales</i>.'),
        ('<b>Message 7 — genererBulletin()</b> : Delegation au PDFService '
         '(ReportLab) pour produire un bulletin conforme aux normes legales '
         '(format standardise, mentions obligatoires, cachet de l\'entreprise).'),
        ('<b>Message 10 — rapportComplet()</b> : Retour des statistiques consolides '
         '(masse salariale totale, distribution des primes, ecarts vs mois precedent) '
         'pour alimenter le tableau de bord de direction.'),
    ]
    for n in seq2_notes:
        S += [Paragraph(f'&bull; {n}', BODY), Spacer(1, 0.1*cm)]

    S += [Spacer(1, 0.3*cm), embed(make_seq_salaire(), w=16),
          Paragraph('Figure 3 — Diagramme de Sequence : Calcul mensuel des salaires et generation des bulletins', CAPTION),
          PageBreak()]

    # ── 4. ETAT — CONTRAT ─────────────────────────────────────────────────
    S += [Paragraph("4.  Diagramme d'Etat-Transition — Contrat de Travail", H1), hr(),
          Paragraph(
              '<b>Contexte :</b> Ce diagramme modelise le cycle de vie complet '
              'd\'un contrat de travail (CDI, CDD, Interim). Il couvre l\'integralite '
              'des scenarios possibles de la creation jusqu\'a l\'archivage legal, '
              'en passant par les suspensions disciplinaires et les resiliations anticipees.',
              BODY), Spacer(1, 0.2*cm),
          Paragraph('Description des etats :', H2)]

    st1_notes = [
        ('<b>BROUILLON</b> : Etat initial a la creation. Les donnees contractuelles '
         'sont editables. Le service RH valide le contenu avant soumission a signature.'),
        ('<b>EN ATTENTE DE SIGNATURE</b> : Contrat finalise, en attente de signature '
         'des deux parties (employe + direction). Peut etre annule a ce stade sans '
         'consequences juridiques.'),
        ('<b>ACTIF</b> : Contrat en vigueur. L\'employe est operationnel. '
         'Trois transitions de sortie : suspension (reversible), expiration '
         'naturelle (automatique a dateFin), ou resilisation anticipee (decision RH).'),
        ('<b>SUSPENDU</b> : Etat temporaire suite a une procedure disciplinaire '
         'ou une enquete interne. Reversible vers ACTIF apres levee de la suspension.'),
        ('<b>ARCHIVE</b> : Conservation legale du contrat selon la reglementation '
         '(duree minimale de 5 ans). L\'acces est restreint au departement legal.'),
    ]
    for n in st1_notes:
        S += [Paragraph(f'&bull; {n}', BODY), Spacer(1, 0.1*cm)]

    S += [Spacer(1, 0.3*cm), embed(make_state_contrat(), w=16),
          Paragraph("Figure 4 — Diagramme d'Etat-Transition : Cycle de vie du contrat de travail", CAPTION),
          PageBreak()]

    # ── 5. ETAT — CONGE ───────────────────────────────────────────────────
    S += [Paragraph("5.  Diagramme d'Etat-Transition — Demande de Conge", H1), hr(),
          Paragraph(
              '<b>Contexte :</b> Ce diagramme trace le parcours d\'une demande de '
              'conge depuis sa creation par l\'employe jusqu\'a sa cloture apres '
              'expiration du conge. Il supporte les types : annuel, maladie '
              'et exceptionnel (conformement au cahier des charges).',
              BODY), Spacer(1, 0.2*cm),
          Paragraph('Description des etats et transitions :', H2)]

    st2_notes = [
        ('<b>BROUILLON → SOUMISE</b> : Transition gardee par la verification des '
         'droits acquis. Si l\'employe n\'a pas suffisamment de jours, la transition '
         'est bloquee avec message d\'erreur.'),
        ('<b>SOUMISE → EN COURS D\'EXAMEN</b> : Prise en charge par le gestionnaire. '
         'Un timestamp de reception est enregistre pour le suivi du delai de traitement '
         '(objectif < 24h selon les KPIs).'),
        ('<b>EN COURS → TERMINEE</b> : Transition automatique declenchee par un '
         'scheduler Django (cron job) a la dateFin. Le compteur de jours '
         'de conge est mis a jour.'),
        ('<b>Annulation</b> : Possible depuis SOUMISE ou APPROUVEE (avant dateDebut). '
         'Si le conge est annule apres approbation, les droits acquis sont integralement '
         'restitues au compteur de l\'employe.'),
    ]
    for n in st2_notes:
        S += [Paragraph(f'&bull; {n}', BODY), Spacer(1, 0.1*cm)]

    S += [Spacer(1, 0.3*cm), embed(make_state_conge(), w=16),
          Paragraph("Figure 5 — Diagramme d'Etat-Transition : Cycle de vie d'une demande de conge", CAPTION),
          PageBreak()]

    # ── 6. ETAT — EMPLOYE ─────────────────────────────────────────────────
    S += [Paragraph("6.  Diagramme d'Etat-Transition — Cycle de Vie de l'Employe", H1), hr(),
          Paragraph(
              '<b>Contexte :</b> Ce diagramme est le plus complexe du document. '
              'Il modelise l\'integralite du parcours d\'un employe dans l\'entreprise, '
              'depuis le statut de candidat jusqu\'aux etats terminaux '
              '(licenciement, demission, retraite), en couvrant toutes les '
              'situations intermediaires.',
              BODY), Spacer(1, 0.2*cm),
          Paragraph('Etats et transitions critiques :', H2)]

    st3_notes = [
        ('<b>CANDIDAT → PERIODE D\'ESSAI</b> : Recrutement valide. Un contrat '
         'temporaire (CDD ou CDI avec clause d\'essai) est cree automatiquement.'),
        ('<b>PERIODE D\'ESSAI → ACTIF</b> : Confirmation apres evaluation positive. '
         'Le contrat est convertis ou confirme. L\'employe obtient tous ses droits.'),
        ('<b>ACTIF ↔ EN CONGE</b> : Transition bidirectionnelle et non-destructrice. '
         'La paie continue selon le type de conge (paye/non paye).'),
        ('<b>ACTIF ↔ SUSPENDU</b> : Suite a une faute disciplinaire. '
         'L\'acces au systeme est suspendu. Reversible apres fin de la procedure.'),
        ('<b>ACTIF ↔ EN FORMATION</b> : Envoi en formation professionnelle. '
         'Le poste est maintenu et les evaluations tiennent compte des nouvelles competences acquises.'),
        ('<b>Etats terminaux</b> : LICENCIE, DEMISSIONNAIRE, RETRAITE. '
         'Tous declenchent la cloture du dossier et l\'archivage legal '
         'des donnees RH conformement au RGPD.'),
    ]
    for n in st3_notes:
        S += [Paragraph(f'&bull; {n}', BODY), Spacer(1, 0.1*cm)]

    S += [Spacer(1, 0.3*cm), embed(make_state_employe(), w=16),
          Paragraph("Figure 6 — Diagramme d'Etat-Transition : Cycle de vie complet d'un employe", CAPTION),
          PageBreak()]

    # ── SYNTHESE ──────────────────────────────────────────────────────────
    S += [Paragraph('Synthese de la Conception Orientee Objet', H1), hr()]

    synth = [
        ('<b>Principes SOLID appliques :</b> '
         'SRP (chaque classe a une seule responsabilite), '
         'OCP (les sous-classes etendent sans modifier Utilisateur), '
         'LSP (Employe/GestionnaireRH/Administrateur substituables), '
         'ISP (interfaces specifiques par role), '
         'DIP (les modules haut niveau ne dependent pas des details).'),
        ('<b>Patterns de conception recommandes :</b> '
         '<i>Strategy</i> pour le calcul des salaires selon le type de contrat. '
         '<i>Observer</i> pour les notifications (NotifService). '
         '<i>Repository</i> (Django ORM) pour isoler la couche de persistance. '
         '<i>Factory</i> pour la creation des differents types de contrats.'),
        ('<b>Architecture MVC Django :</b> '
         'Les classes metier = <i>Models</i> Django avec leurs migrations. '
         'Les diagrammes de sequence = <i>Views/Controllers</i> Django. '
         'Les enumerations (TypeContrat, StatutConge, RoleEnum) = '
         '<i>django.db.models.IntegerChoices</i> ou <i>TextChoices</i>.'),
        ('<b>Securite et conformite :</b> '
         'AuditLog assure la tracabilite complete (exigence RGPD). '
         'motDePasse stocke apres hashage SHA-256 (ou bcrypt). '
         'Sessions Django + tokens CSRF. '
         'Droits d\'acces granulaires par role (Administrateur > GestionnaireRH > Employe).'),
    ]
    for n in synth:
        S += [Paragraph(f'&bull; {n}', BODY), Spacer(1, 0.2*cm)]

    doc.build(S)
    print(f'[OK] PDF genere : {output_path}')


if __name__ == '__main__':
    build_pdf('C:/projetPython/diagrammes_uml_alphatech.pdf')
