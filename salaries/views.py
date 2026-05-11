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
            messages.error(request, "Accès refusé.")
            return redirect('dashboard:index')
        return view_func(request, *args, **kwargs)

    return wrapper


@login_required
def salaire_list(request):
    salaires = Salaire.objects.select_related('employe__utilisateur').order_by('-annee', '-mois')
    sel_mois = request.GET.get('mois', '')
    sel_annee = request.GET.get('annee', '')

    if sel_mois:
        try:
            salaires = salaires.filter(mois=int(sel_mois))
        except (TypeError, ValueError):
            pass

    if sel_annee:
        try:
            salaires = salaires.filter(annee=int(sel_annee))
        except (TypeError, ValueError):
            pass

    total_net = salaires.aggregate(total=Sum('salaire_net'))['total'] or 0

    return render(request, 'salaries/list.html', {
        'salaires': salaires,
        'sel_mois': sel_mois,
        'sel_annee': sel_annee,
        'total_net': total_net,
    })


@login_required
@rh_required
def salaire_create(request):
    form = SalaireForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Salaire enregistré.')
        return redirect('salaries:list')
    return render(request, 'salaries/form.html', {
        'form': form,
        'titre': 'Nouveau salaire',
    })


@login_required
@rh_required
def salaire_edit(request, pk):
    salaire = get_object_or_404(Salaire, pk=pk)
    form = SalaireForm(request.POST or None, instance=salaire)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Salaire mis à jour.')
        return redirect('salaries:list')
    return render(request, 'salaries/form.html', {
        'form': form,
        'titre': 'Modifier salaire',
        'salaire': salaire,
    })


@login_required
@rh_required
def calcul_masse(request):
    if request.method != 'POST':
        return redirect('salaries:list')

    mois = request.POST.get('mois')
    annee = request.POST.get('annee')

    try:
        mois = int(mois)
        annee = int(annee)
    except (TypeError, ValueError):
        messages.error(request, 'Mois ou année invalide.')
        return redirect('salaries:list')

    employes = Employe.objects.filter(statut='ACTIF').select_related('poste')
    total = 0

    for employe in employes:
        brut = employe.poste.grille_salaire if employe.poste and employe.poste.grille_salaire else 0
        salaire, created = Salaire.objects.get_or_create(
            employe=employe,
            mois=mois,
            annee=annee,
            defaults={
                'salaire_brut': brut,
                'primes': 0,
                'deductions': 0,
            }
        )
        if not created:
            salaire.salaire_brut = brut
            salaire.primes = 0
            salaire.deductions = 0
            salaire.save()
        total += 1

    messages.success(request, f'Masse salariale générée pour {total} employé(s).')
    return redirect('salaries:list')
