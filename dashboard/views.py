from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from employees.models import Employe, Service
from contracts.models import Contrat
from leaves.models import DemandeConge
from salaries.models import Salaire
from tasks.models import Tache
from django.db.models import Sum, Count
from django.utils import timezone


@login_required
def index(request):
    user = request.user
    now  = timezone.now()

    if user.can_manage:
        stats = {
            'nb_employes':    Employe.objects.filter(statut='ACTIF').count(),
            'nb_services':    Service.objects.count(),
            'conges_attente': DemandeConge.objects.filter(statut='SOUMISE').count(),
            'contrats_actifs': Contrat.objects.filter(statut='ACTIF').count(),
            'taches_en_cours': Tache.objects.filter(statut='EN_COURS').count(),
            'masse_salariale': Salaire.objects.filter(
                mois=now.month, annee=now.year
            ).aggregate(t=Sum('salaire_net'))['t'] or 0,
        }
        conges_recents  = DemandeConge.objects.filter(statut='SOUMISE').select_related(
            'employe__utilisateur').order_by('-created_at')[:5]
        taches_urgentes = Tache.objects.filter(
            statut__in=['CREEE', 'ASSIGNEE', 'EN_COURS'],
            priorite__in=['HAUTE', 'URGENTE']
        ).select_related('assigne_a__utilisateur')[:5]
        employes_par_service = list(
            Service.objects.annotate(nb=Count('employes')).values('nom', 'nb')
        )
    else:
        try:
            emp = user.employe
            stats = {
                'mes_conges':    DemandeConge.objects.filter(employe=emp).count(),
                'mes_taches':    Tache.objects.filter(assigne_a=emp, statut='EN_COURS').count(),
                'mes_salaires':  Salaire.objects.filter(employe=emp).count(),
                'contrat_actif': Contrat.objects.filter(employe=emp, statut='ACTIF').first(),
            }
            conges_recents  = DemandeConge.objects.filter(employe=emp).order_by('-created_at')[:5]
            taches_urgentes = Tache.objects.filter(assigne_a=emp).order_by('-created_at')[:5]
            employes_par_service = []
        except Exception:
            stats = {}
            conges_recents = []
            taches_urgentes = []
            employes_par_service = []

    return render(request, 'dashboard/index.html', {
        'stats':               stats,
        'conges_recents':      conges_recents,
        'taches_urgentes':     taches_urgentes,
        'employes_par_service': employes_par_service,
    })
