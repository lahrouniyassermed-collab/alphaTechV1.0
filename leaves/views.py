from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import DemandeConge
from .forms import DemandeCongeForm, RefusForm


@login_required
def conge_list(request):
    user = request.user
    if user.can_manage:
        conges = DemandeConge.objects.select_related('employe__utilisateur')
    else:
        conges = DemandeConge.objects.filter(employe=user.employe)
    statut = request.GET.get('statut', '')
    if statut:
        conges = conges.filter(statut=statut)
    return render(request, 'leaves/list.html', {
        'conges': conges,
        'statuts': DemandeConge.Statut.choices,
        'sel_statut': statut,
    })


@login_required
def conge_create(request):
    try:
        emp = request.user.employe
    except Exception:
        messages.error(request, "Vous n'avez pas de fiche employe associee.")
        return redirect('dashboard:index')
    form = DemandeCongeForm(request.POST or None, employe=emp)
    if request.method == 'POST' and form.is_valid():
        d = form.save(commit=False)
        d.employe = emp
        d.statut  = DemandeConge.Statut.SOUMISE
        d.save()
        messages.success(request, "Demande soumise avec succes.")
        return redirect('leaves:list')
    return render(request, 'leaves/form.html', {
        'form': form,
        'titre': 'Nouvelle demande de conge',
        'employe': emp,
    })


@login_required
def conge_detail(request, pk):
    c = get_object_or_404(DemandeConge, pk=pk)
    
    # ========== CONTROLE D'ACCES ==========
    if not request.user.can_manage and c.employe.utilisateur != request.user:
        messages.error(request, "Accès refusé : ce congé ne vous appartient pas.")
        return redirect('leaves:list')
    
    refus_form = RefusForm()
    return render(request, 'leaves/detail.html', {'c': c, 'refus_form': refus_form})


@login_required
def conge_approuver(request, pk):
    # ========== CONTROLE D'ACCES ==========
    if not request.user.can_manage:
        messages.error(request, "Accès refusé : vous n'avez pas les droits requis.")
        return redirect('leaves:list')
    
    c = get_object_or_404(DemandeConge, pk=pk)
    c.statut     = DemandeConge.Statut.APPROUVEE
    c.valide_par = request.user
    c.save()
    messages.success(request, f"Conge de {c.employe} approuve.")
    return redirect('leaves:list')


@login_required
def conge_refuser(request, pk):
    # ========== CONTROLE D'ACCES ==========
    if not request.user.can_manage:
        messages.error(request, "Accès refusé : vous n'avez pas les droits requis.")
        return redirect('leaves:list')
    
    c = get_object_or_404(DemandeConge, pk=pk)
    if request.method == 'POST':
        form = RefusForm(request.POST)
        if form.is_valid():
            c.statut      = DemandeConge.Statut.REFUSEE
            c.valide_par  = request.user
            c.motif_refus = form.cleaned_data['motif_refus']
            c.save()
            messages.warning(request, f"Conge de {c.employe} refuse.")
            return redirect('leaves:list')
    return redirect('leaves:detail', pk=pk)


@login_required
def conge_annuler(request, pk):
    c = get_object_or_404(DemandeConge, pk=pk)
    
    # ========== CONTROLE D'ACCES ==========
    if not request.user.can_manage and c.employe.utilisateur != request.user:
        messages.error(request, "Accès refusé : vous ne pouvez pas annuler ce congé.")
        return redirect('leaves:list')
    
    if request.method == 'POST':
        c.statut = DemandeConge.Statut.ANNULEE
        c.save()
        messages.info(request, "Demande annulee.")
    return redirect('leaves:list')