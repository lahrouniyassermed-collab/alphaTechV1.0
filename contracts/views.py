from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import io
from .models import Contrat
from .forms import ContratForm


def rh_required(view_func):
    from functools import wraps
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.can_manage:
            messages.error(request, "Acces refuse.")
            return redirect('dashboard:index')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def contrat_list(request):
    contrats = Contrat.objects.select_related('employe__utilisateur')
    statut = request.GET.get('statut', '')
    if statut:
        contrats = contrats.filter(statut=statut)
    return render(request, 'contracts/list.html', {
        'contrats': contrats,
        'statuts': Contrat.Statut.choices,
        'sel_statut': statut,
    })


@login_required
def contrat_detail(request, pk):
    c = get_object_or_404(Contrat, pk=pk)
    return render(request, 'contracts/detail.html', {'c': c})


@rh_required
def contrat_create(request):
    form = ContratForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Contrat cree.")
        return redirect('contracts:list')
    return render(request, 'contracts/form.html', {'form': form, 'titre': 'Nouveau contrat'})


@rh_required
def contrat_edit(request, pk):
    c = get_object_or_404(Contrat, pk=pk)
    form = ContratForm(request.POST or None, instance=c)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Contrat mis a jour.")
        return redirect('contracts:detail', pk=pk)
    return render(request, 'contracts/form.html', {'form': form, 'titre': 'Modifier contrat', 'c': c})


_MISSIONS_PAR_POSTE = {
    "Developpeur Senior": [
        "Concevoir, développer et maintenir des applications logicielles selon les standards AlphaTech.",
        "Participer aux revues de code et garantir la qualité technique des livrables.",
        "Encadrer les développeurs juniors et contribuer aux choix d'architecture technique.",
        "Rédiger la documentation technique et fonctionnelle des projets.",
        "Assurer la veille technologique et proposer des améliorations continues.",
    ],
    "Gestionnaire RH": [
        "Gérer l'administration du personnel : contrats, congés, absences, paie.",
        "Piloter le processus de recrutement : offres, entretiens, intégration des nouveaux collaborateurs.",
        "Assurer le suivi des formations et du développement des compétences.",
        "Veiller à l'application du règlement intérieur et du Code du Travail marocain.",
        "Produire les reportings RH mensuels à destination de la Direction.",
    ],
    "Analyste Financier": [
        "Analyser les états financiers et produire des rapports de gestion mensuels.",
        "Élaborer les budgets prévisionnels et suivre leur exécution.",
        "Assurer la comptabilité générale et analytique de la société.",
        "Gérer les relations avec les banques, auditeurs et administrations fiscales.",
        "Proposer des optimisations financières et alerter sur les risques budgétaires.",
    ],
}

_MISSIONS_DEFAUT = [
    "Exécuter les tâches assignées par la hiérarchie dans le cadre du poste occupé.",
    "Respecter les procédures internes et contribuer aux objectifs du service.",
    "Rendre compte régulièrement de l'avancement de ses travaux à son responsable.",
    "Participer aux réunions d'équipe et aux projets transversaux de l'entreprise.",
    "Toute autre mission confiée par la Direction en lien avec ses compétences.",
]


def _build_contrat_pdf(c):
    """Génère le PDF complet d'un contrat basé sur les données réelles AlphaTech."""
    import datetime
    emp  = c.employe
    est_cdi   = c.type_contrat == 'CDI'
    est_cdd   = c.type_contrat == 'CDD'
    est_stage = c.type_contrat == 'STAGE'

    BLEU    = colors.HexColor('#1a4f8a')
    GRIS    = colors.HexColor('#cccccc')
    BLEU_L  = colors.HexColor('#eef3fb')
    BLEU_LL = colors.HexColor('#f7f9fd')

    titre_s   = ParagraphStyle('T',  fontSize=15, fontName='Helvetica-Bold', alignment=TA_CENTER, spaceAfter=3)
    sous_s    = ParagraphStyle('S',  fontSize=10, fontName='Helvetica',      alignment=TA_CENTER, spaceAfter=2, textColor=colors.grey)
    article_s = ParagraphStyle('A',  fontSize=11, fontName='Helvetica-Bold', spaceBefore=14, spaceAfter=5, textColor=BLEU)
    corps_s   = ParagraphStyle('C',  fontSize=10, fontName='Helvetica',      alignment=TA_JUSTIFY, leading=16, spaceAfter=4)
    bullet_s  = ParagraphStyle('B',  fontSize=10, fontName='Helvetica',      leading=15, leftIndent=18, spaceAfter=2)
    petit_s   = ParagraphStyle('P',  fontSize=8,  fontName='Helvetica',      alignment=TA_CENTER, textColor=colors.grey)
    italique_s= ParagraphStyle('I',  fontSize=10, fontName='Helvetica-Oblique', alignment=TA_CENTER, spaceAfter=10)

    def art(num, titre_art):
        label = f"Article {num} — {titre_art}" if num else titre_art
        return Paragraph(label, article_s)

    def p(txt):
        return Paragraph(txt, corps_s)

    def hr():
        return HRFlowable(width="100%", thickness=1, color=GRIS)

    # ── Données réelles du projet ─────────────────────────────────────────────
    poste_titre   = emp.poste.titre   if emp.poste   else "Poste à définir"
    service_nom   = emp.service.nom   if emp.service else "—"
    grille_sal    = emp.poste.grille_salaire if emp.poste else 0

    date_nais_f   = emp.date_naissance.strftime('%d/%m/%Y') if emp.date_naissance else "—"
    date_debut_c  = c.date_debut.strftime('%d/%m/%Y')
    date_fin_f    = c.date_fin.strftime('%d/%m/%Y') if c.date_fin else "Indéterminée"
    aujourd_hui   = datetime.date.today().strftime('%d/%m/%Y')

    missions = _MISSIONS_PAR_POSTE.get(poste_titre, _MISSIONS_DEFAUT)

    if est_cdi:
        type_long     = "CONTRAT DE TRAVAIL À DURÉE INDÉTERMINÉE (CDI)"
        periode_essai = "trois (3) mois"
    elif est_cdd:
        type_long     = "CONTRAT DE TRAVAIL À DURÉE DÉTERMINÉE (CDD)"
        periode_essai = "un (1) mois"
    elif est_stage:
        type_long     = "CONVENTION DE STAGE"
        periode_essai = None
    else:
        type_long     = "CONTRAT DE TRAVAIL — INTÉRIM"
        periode_essai = "quinze (15) jours"

    E = []

    # ══ EN-TÊTE ══════════════════════════════════════════════════════════════
    E.append(Paragraph("ALPHATECH SARL", titre_s))
    E.append(Paragraph(
        "Société spécialisée en développement logiciel et solutions informatiques &nbsp;|&nbsp; "
        "Siège : Casablanca, Maroc &nbsp;|&nbsp; RC : 123456 &nbsp;|&nbsp; IF : 78901234",
        petit_s))
    E.append(Spacer(1, 0.3*cm))
    E.append(HRFlowable(width="100%", thickness=3, color=BLEU))
    E.append(Spacer(1, 0.4*cm))
    E.append(Paragraph(type_long, titre_s))
    E.append(Paragraph(f"Référence : {c.numero}  —  Établi le {aujourd_hui}", sous_s))
    E.append(Spacer(1, 0.4*cm))
    E.append(hr())

    # ══ ENTRE LES SOUSSIGNÉS ═════════════════════════════════════════════════
    E.append(art("", "ENTRE LES SOUSSIGNÉS"))
    E.append(p(
        "<b>L'Employeur :</b> La société <b>ALPHATECH SARL</b>, spécialisée dans le développement "
        "de logiciels de gestion et solutions informatiques, immatriculée au RC de Casablanca "
        "sous le numéro 123456, dont le siège social est sis à Casablanca, Maroc, "
        "représentée par son Directeur Général, ci-après dénommée <i>« l'Entreprise »</i>."
    ))
    E.append(Spacer(1, 0.15*cm))
    E.append(p("<b>D'UNE PART,</b>"))
    E.append(Spacer(1, 0.15*cm))
    E.append(p("<b>ET</b>"))
    E.append(Spacer(1, 0.15*cm))
    E.append(p(
        f"<b>Le Salarié :</b> M./Mme <b>{emp.nom_complet}</b>, "
        f"né(e) le <b>{date_nais_f}</b>, "
        f"demeurant à : {emp.adresse or '.........................................'}, "
        f"CIN n° : ..................., "
        f"Matricule AlphaTech : <b>{emp.matricule}</b>, "
        f"ci-après dénommé(e) <i>« le Salarié »</i>."
    ))
    E.append(Spacer(1, 0.15*cm))
    E.append(p("<b>D'AUTRE PART,</b>"))
    E.append(Spacer(1, 0.25*cm))
    E.append(p(
        "Il a été convenu et arrêté ce qui suit, conformément aux dispositions "
        "de la loi n° 65-99 portant Code du Travail marocain :"
    ))
    E.append(hr())

    # ══ ARTICLE 1 — OBJET ════════════════════════════════════════════════════
    E.append(art(1, "Objet du Contrat"))
    if est_cdi:
        E.append(p(
            f"Le présent contrat engage <b>{emp.nom_complet}</b> en qualité de "
            f"<b>{poste_titre}</b> au sein du département <b>{service_nom}</b> d'AlphaTech SARL, "
            f"à compter du <b>{date_debut_c}</b>, pour une durée indéterminée, "
            "conformément à l'article 16 du Code du Travail."
        ))
    elif est_cdd:
        E.append(p(
            f"Le présent contrat engage <b>{emp.nom_complet}</b> en qualité de "
            f"<b>{poste_titre}</b> au sein du département <b>{service_nom}</b> d'AlphaTech SARL, "
            f"du <b>{date_debut_c}</b> au <b>{date_fin_f}</b>. "
            "Ce contrat est conclu pour répondre à un accroissement temporaire d'activité. "
            "Il ne pourra être renouvelé qu'une (1) seule fois, dans la limite d'un (1) an au total."
        ))
    elif est_stage:
        E.append(p(
            f"La présente convention accueille <b>{emp.nom_complet}</b> en stage au poste de "
            f"<b>{poste_titre}</b> — département <b>{service_nom}</b>, "
            f"du <b>{date_debut_c}</b> au <b>{date_fin_f}</b>."
        ))
    else:
        E.append(p(
            f"Le présent contrat engage <b>{emp.nom_complet}</b> en mission d'intérim "
            f"au poste de <b>{poste_titre}</b> — département <b>{service_nom}</b>, "
            f"du <b>{date_debut_c}</b> au <b>{date_fin_f}</b>."
        ))

    # ══ ARTICLE 2 — FONCTIONS ════════════════════════════════════════════════
    E.append(art(2, f"Fonctions — {poste_titre} / Département {service_nom}"))
    E.append(p(
        f"Dans le cadre de ses fonctions de <b>{poste_titre}</b> au département "
        f"<b>{service_nom}</b>, le Salarié aura notamment pour missions :"
    ))
    for m in missions:
        E.append(Paragraph(f"• {m}", bullet_s))
    E.append(p(
        "La Direction d'AlphaTech se réserve le droit d'adapter ces attributions selon "
        "l'évolution des projets et des besoins du département, dans le respect "
        "de la qualification et de la grille salariale du Salarié."
    ))

    # ══ ARTICLE 3 — DURÉE ET LIEU ════════════════════════════════════════════
    E.append(art(3, "Durée et Lieu de Travail"))
    if est_cdi:
        E.append(p(
            f"Le contrat prend effet le <b>{date_debut_c}</b> pour une durée indéterminée. "
            f"Le Salarié exerce ses fonctions au siège d'AlphaTech SARL, Casablanca. "
            "Il peut être amené à intervenir sur des sites clients ou partenaires "
            "dans le cadre de missions ponctuelles remboursées par l'Entreprise."
        ))
    else:
        E.append(p(
            f"Le contrat prend effet le <b>{date_debut_c}</b> et prend fin le <b>{date_fin_f}</b>. "
            f"Le Salarié exerce ses fonctions au siège d'AlphaTech SARL, Casablanca."
        ))
    if periode_essai:
        E.append(p(
            f"<b>Période d'essai :</b> Le présent contrat est soumis à une période d'essai de "
            f"<b>{periode_essai}</b> à compter de la prise de fonction, durant laquelle "
            "chaque partie peut y mettre fin sans préavis ni indemnité "
            "(articles 13 et 14 du Code du Travail)."
        ))

    # ══ ARTICLE 4 — RÉMUNÉRATION ═════════════════════════════════════════════
    E.append(art(4, "Rémunération"))
    E.append(p(
        f"En contrepartie de ses services, le Salarié perçoit un <b>salaire brut mensuel "
        f"de {c.salaire_brut:,.0f} MAD</b> ({c.salaire_brut:,.0f} dirhams), "
        "versé à terme échu le dernier jour ouvrable du mois par virement bancaire. "
        f"Ce salaire correspond à la grille du poste <b>{poste_titre}</b> "
        f"(grille de référence : {grille_sal:,.0f} MAD)."
    ))
    E.append(p(
        "Des retenues obligatoires s'appliquent conformément à la législation : "
        "cotisations CNSS, AMO et IR. Une fiche de paie détaillée est remise chaque mois. "
        "La rémunération est révisée annuellement lors de l'entretien d'évaluation."
    ))
    if est_cdd:
        indemnite = float(c.salaire_brut) * (c.date_fin - c.date_debut).days / 30 * 0.05
        E.append(p(
            f"À l'issue du contrat, le Salarié percevra une <b>indemnité de fin de CDD "
            f"d'environ {indemnite:,.0f} MAD</b> (5 % du total des salaires bruts versés), "
            "conformément à l'article 32 du Code du Travail."
        ))

    # ══ ARTICLE 5 — HORAIRES ═════════════════════════════════════════════════
    E.append(art(5, "Horaires de Travail"))
    E.append(p(
        "La durée de travail est de <b>44 heures par semaine</b> (article 184 du Code du Travail), "
        "réparties du lundi au vendredi de 08h30 à 17h30 avec une pause d'une heure. "
        "AlphaTech applique également une politique de flexibilité des horaires pour les équipes techniques, "
        "dans la limite des plages fixes de présence (10h00 – 16h00). "
        "Les heures supplémentaires sont majorées de 25 % en semaine et 50 % le week-end."
    ))

    # ══ ARTICLE 6 — CONGÉS ═══════════════════════════════════════════════════
    E.append(art(6, "Congés Annuels"))
    E.append(p(
        f"Le Salarié dispose de <b>{emp.jours_conge_annuels} jours ouvrables de congé annuel payé</b>, "
        f"calculés sur la base de <b>{emp.anciennete} an(s) d'ancienneté</b> "
        "selon la politique RH d'AlphaTech :"
    ))
    for ligne in [
        "Ancienneté < 2 ans  →  18 jours / an",
        "Ancienneté 2 – 5 ans  →  22 jours / an",
        "Ancienneté > 5 ans  →  26 jours / an",
    ]:
        E.append(Paragraph(f"• {ligne}", bullet_s))
    E.append(p(
        "Les demandes de congé sont soumises via le système de gestion interne AlphaTech "
        "au moins 15 jours à l'avance, et validées par le responsable du département."
    ))

    # ══ ARTICLE 7 — AVANTAGES ALPHATECH ══════════════════════════════════════
    E.append(art(7, "Avantages AlphaTech"))
    avantages = [
        "Affiliation CNSS et couverture AMO (Assurance Maladie Obligatoire).",
        "Mutuelle complémentaire prise en charge à 50 % par l'Entreprise.",
        "Équipement informatique fourni (ordinateur portable, accès VPN, licences logicielles).",
        "Formation continue et accès aux plateformes de e-learning professionnelles.",
        "Remboursement des frais de déplacement sur justificatifs selon la politique interne.",
    ]
    if service_nom == "Developpement":
        avantages.append("Accès aux conférences techniques et participation aux hackathons AlphaTech.")
    elif service_nom == "Ressources Humaines":
        avantages.append("Accès aux outils SIRH et aux formations certifiantes RH.")
    elif service_nom == "Finance":
        avantages.append("Accès aux outils de reporting financier et formations comptables agréées.")
    for av in avantages:
        E.append(Paragraph(f"• {av}", bullet_s))

    # ══ ARTICLE 8 — OBLIGATIONS ══════════════════════════════════════════════
    E.append(art(8, "Obligations du Salarié"))
    E.append(p("Le Salarié s'engage à :"))
    for ob in [
        "Exécuter ses missions avec sérieux, diligence et dans le respect des délais convenus.",
        "Respecter le règlement intérieur d'AlphaTech et les procédures du département.",
        "Utiliser les outils et ressources mis à disposition uniquement à des fins professionnelles.",
        "Informer immédiatement sa hiérarchie de toute absence ou difficulté impactant ses missions.",
        "Ne pas exercer d'activité concurrente sans accord écrit préalable de la Direction.",
        "Restituer, en fin de contrat, le matériel, les accès et les données appartenant à AlphaTech.",
    ]:
        E.append(Paragraph(f"• {ob}", bullet_s))

    # ══ ARTICLE 9 — CONFIDENTIALITÉ ══════════════════════════════════════════
    E.append(art(9, "Confidentialité et Propriété Intellectuelle"))
    E.append(p(
        "Le Salarié s'engage à ne divulguer aucune information confidentielle d'AlphaTech — "
        "code source, données clients, procédés, offres commerciales, architecture système — "
        "pendant toute la durée du contrat et durant <b>deux (2) ans</b> après sa fin. "
        "Toute création (logiciel, algorithme, document) réalisée dans le cadre des fonctions "
        "appartient exclusivement à AlphaTech SARL."
    ))

    # ══ ARTICLE 10 — RUPTURE ═════════════════════════════════════════════════
    E.append(art(10, "Rupture du Contrat"))
    if est_cdi:
        E.append(p("Le préavis applicable en cas de rupture est le suivant :"))
        for pr in [
            f"Période d'essai ({periode_essai}) : aucun préavis.",
            "Ancienneté < 1 an : 8 jours de préavis.",
            "Ancienneté 1 – 5 ans : 1 mois de préavis.",
            "Ancienneté > 5 ans : 2 mois de préavis.",
        ]:
            E.append(Paragraph(f"• {pr}", bullet_s))
        E.append(p(
            f"Le Salarié a actuellement <b>{emp.anciennete} an(s) d'ancienneté</b>. "
            "En cas de licenciement sans faute grave, une indemnité légale de licenciement "
            "est versée conformément aux articles 52 et suivants du Code du Travail."
        ))
    elif est_cdd:
        E.append(p(
            f"Le contrat prend fin de plein droit le <b>{date_fin_f}</b>. "
            "Une rupture anticipée n'est possible qu'en cas de faute grave, force majeure "
            "ou accord mutuel écrit. Toute rupture abusive engage la responsabilité "
            "de la partie fautive à hauteur des salaires restant dus jusqu'au terme."
        ))
    else:
        E.append(p(
            f"Le contrat prend fin le <b>{date_fin_f}</b>. "
            "Chaque partie peut y mettre fin avant terme avec un préavis de 15 jours."
        ))

    # ══ ARTICLE 11 — DISPOSITIONS GÉNÉRALES ══════════════════════════════════
    E.append(art(11, "Dispositions Générales"))
    E.append(p(
        "Le présent contrat est soumis au droit marocain (loi n° 65-99 — Code du Travail). "
        "Tout litige sera soumis aux tribunaux compétents de Casablanca après tentative de "
        "résolution amiable. Le contrat est établi en deux (2) exemplaires originaux. "
        "Toute modification requiert un avenant signé des deux parties."
    ))

    if c.description:
        E.append(art(12, "Clauses Particulières"))
        E.append(p(c.description))

    # ══ SIGNATURES ════════════════════════════════════════════════════════════
    E.append(Spacer(1, 0.8*cm))
    E.append(hr())
    E.append(Spacer(1, 0.4*cm))
    E.append(Paragraph(
        f"Fait à Casablanca, le {aujourd_hui}, en deux (2) exemplaires originaux.",
        italique_s
    ))
    cs_s = ParagraphStyle('cs', fontSize=9, fontName='Helvetica-Oblique', alignment=TA_CENTER)
    sig_data = [
        [Paragraph("<b>Pour AlphaTech SARL</b>", corps_s), "",
         Paragraph("<b>Le Salarié</b>", corps_s)],
        [Paragraph("Le Directeur Général", corps_s), "",
         Paragraph(emp.nom_complet, corps_s)],
        [Paragraph("&nbsp;", corps_s), "", Paragraph("&nbsp;", corps_s)],
        [Paragraph("&nbsp;", corps_s), "", Paragraph("&nbsp;", corps_s)],
        [Paragraph("&nbsp;", corps_s), "", Paragraph("&nbsp;", corps_s)],
        [Paragraph("________________________", corps_s), "",
         Paragraph("________________________", corps_s)],
        [Paragraph("<i>Cachet et Signature</i>", cs_s), "",
         Paragraph("<i>Signature précédée de « Lu et approuvé »</i>", cs_s)],
    ]
    t_sig = Table(sig_data, colWidths=[7*cm, 2*cm, 7*cm])
    t_sig.setStyle(TableStyle([
        ('ALIGN',  (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    E.append(t_sig)
    E.append(Spacer(1, 0.4*cm))
    E.append(hr())
    E.append(Paragraph(
        f"AlphaTech SARL — Document confidentiel — Réf. {c.numero} — {aujourd_hui}",
        petit_s
    ))
    return E


@login_required
def contrat_pdf(request, pk):
    c = get_object_or_404(Contrat, pk=pk)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2.5*cm, rightMargin=2.5*cm,
        topMargin=2*cm, bottomMargin=2.5*cm,
    )
    doc.build(_build_contrat_pdf(c))
    buffer.seek(0)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="contrat_{c.numero}.pdf"'
    return response


@rh_required
def contrat_changer_statut(request, pk, statut):
    c = get_object_or_404(Contrat, pk=pk)
    valid = [s[0] for s in Contrat.Statut.choices]
    if statut in valid:
        c.statut = statut
        c.save()
        messages.success(request, f"Statut mis a jour : {c.get_statut_display()}")
    return redirect('contracts:detail', pk=pk)
