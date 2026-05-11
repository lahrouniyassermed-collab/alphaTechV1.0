import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from employees.models import Employe
from .models import Tache
from .forms import TacheForm


def _charges_employes():
    """
    Retourne un dict JSON {employe_id: nb_taches_actives}
    pour alimenter l'avertissement JavaScript du formulaire.
    """
    charges = {}
    for emp in Employe.objects.all():
        actives = Tache.taches_actives_count(emp)
        if actives > 0:
            charges[emp.pk] = actives
    return json.dumps(charges)


@login_required
def tache_list(request):
    user = request.user
    if user.can_manage:
        taches = Tache.objects.select_related('assigne_a__utilisateur', 'cree_par')
    else:
        taches = Tache.objects.filter(assigne_a=user.employe)
    statut = request.GET.get('statut', '')
    if statut:
        taches = taches.filter(statut=statut)
    return render(request, 'tasks/list.html', {
        'taches': taches,
        'statuts': Tache.Statut.choices,
        'sel_statut': statut,
    })


@login_required
def tache_create(request):
    # ========== CONTROLE D'ACCES ==========
    if not request.user.can_manage:
        messages.error(request, "Accès refusé : vous n'avez pas les droits requis.")
        return redirect('tasks:list')
    
    form = TacheForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        t = form.save(commit=False)
        t.cree_par = request.user
        if t.assigne_a:
            t.statut = Tache.Statut.ASSIGNEE
        t.save()
        # Avertissement non bloquant si l'employé est surchargé
        warning = form.get_charge_warning()
        if warning:
            messages.warning(request, warning)
        else:
            messages.success(request, f"Tâche « {t.titre} » créée et assignée à {t.assigne_a.nom_complet if t.assigne_a else '—'}.")
        return redirect('tasks:list')
    return render(request, 'tasks/form.html', {
        'form': form,
        'titre': 'Nouvelle tâche',
        'charges_json': _charges_employes(),
        'max_taches_json': json.dumps(Tache.MAX_TACHES),
    })


@login_required
def tache_edit(request, pk):
    t = get_object_or_404(Tache, pk=pk)
    
    # ========== CONTROLE D'ACCES ==========
    if not request.user.can_manage:
        messages.error(request, "Accès refusé : vous n'avez pas les droits requis.")
        return redirect('tasks:list')
    
    form = TacheForm(request.POST or None, instance=t)
    if request.method == 'POST' and form.is_valid():
        form.save()
        warning = form.get_charge_warning()
        if warning:
            messages.warning(request, warning)
        else:
            messages.success(request, "Tâche mise à jour.")
        return redirect('tasks:list')
    return render(request, 'tasks/form.html', {
        'form': form,
        'titre': 'Modifier tâche',
        't': t,
        'charges_json': _charges_employes(),
        'max_taches_json': json.dumps(Tache.MAX_TACHES),
    })


@login_required
def tache_changer_statut(request, pk, statut):
    t = get_object_or_404(Tache, pk=pk)
    
    # ========== CONTROLE D'ACCES ==========
    # L'employé peut changer le statut de SES propres tâches
    # Le RH/Admin peut changer le statut de toutes les tâches
    if not request.user.can_manage and t.assigne_a.utilisateur != request.user:
        messages.error(request, "Accès refusé : vous ne pouvez pas modifier cette tâche.")
        return redirect('tasks:list')
    
    valid = [s[0] for s in Tache.Statut.choices]
    if statut in valid:
        t.statut = statut
        t.save()
        messages.success(request, f"Statut : {t.get_statut_display()}")
    return redirect('tasks:list')