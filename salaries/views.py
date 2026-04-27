from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from .models import Salaire
from .forms import SalaireForm
from employees.models import Employe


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
def salaire_list(request):
    user = request.user
    if user.can_manage:
        salaires = Salaire.objects.select_related('employe__utilisateur')
    else:
        salaires = Salaire.objects.filter(employe=user.employe)
    mois  = request.GET.get('mois', '')
    annee = request.GET.get('annee', '')
    if mois:
        salaires = salaires.filter(mois=mois)
    if annee:
        salaires = salaires.filter(annee=annee)
    total_net = salaires.aggregate(t=Sum('salaire_net'))['t'] or 0
    return render(request, 'salaries/list.html', {
        'salaires': salaires, 'total_net': total_net,
        'sel_mois': mois, 'sel_annee': annee,
    })


@rh_required
def salaire_create(request):
    form = SalaireForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Salaire enregistre.")
        return redirect('salaries:list')
    return render(request, 'salaries/form.html', {'form': form, 'titre': 'Saisir un salaire'})


@rh_required
def salaire_edit(request, pk):
    s = get_object_or_404(Salaire, pk=pk)
    form = SalaireForm(request.POST or None, instance=s)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Salaire mis a jour.")
        return redirect('salaries:list')
    return render(request, 'salaries/form.html', {'form': form, 'titre': 'Modifier salaire', 's': s})


@rh_required
def calcul_masse(request):
    """Calcul automatique de la masse salariale pour tous les employes actifs."""
    mois  = int(request.POST.get('mois', 0))
    annee = int(request.POST.get('annee', 0))
    if mois and annee:
        actifs = Employe.objects.filter(statut='ACTIF').select_related('poste')
        created = 0
        for emp in actifs:
            base = emp.poste.grille_salaire if emp.poste else 0
            _, c = Salaire.objects.get_or_create(
                employe=emp, mois=mois, annee=annee,
                defaults={'salaire_brut': base, 'salaire_net': base}
            )
            if c:
                created += 1
        messages.success(request, f"{created} bulletins generes pour {mois:02d}/{annee}.")
    return redirect('salaries:list')
