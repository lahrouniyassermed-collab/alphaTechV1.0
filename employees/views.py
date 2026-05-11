from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from .models import Employe, Service, Poste
from .forms import EmployeForm, ServiceForm, PosteForm
from accounts.forms import UtilisateurCreateForm
from accounts.models import Utilisateur
import openpyxl


def rh_required(view_func):
    from functools import wraps
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.can_manage:
            messages.error(request, "Acces refuse.")
            return redirect('dashboard:index')
        return view_func(request, *args, **kwargs)
    return wrapper


# ── Employes ──────────────────────────────────────────────────────────────────

@login_required
def employe_list(request):
    q = request.GET.get('q', '')
    service_id = request.GET.get('service', '')
    statut = request.GET.get('statut', '')
    employes = Employe.objects.select_related('utilisateur', 'service', 'poste')
    if q:
        employes = employes.filter(
            Q(matricule__icontains=q) |
            Q(utilisateur__first_name__icontains=q) |
            Q(utilisateur__last_name__icontains=q)
        )
    if service_id:
        employes = employes.filter(service_id=service_id)
    if statut:
        employes = employes.filter(statut=statut)
    return render(request, 'employees/list.html', {
        'employes': employes,
        'services': Service.objects.all(),
        'statuts':  Employe.Statut.choices,
        'q': q, 'sel_service': service_id, 'sel_statut': statut,
    })


@login_required
def employe_detail(request, pk):
    emp = get_object_or_404(Employe.objects.select_related('utilisateur', 'service', 'poste'), pk=pk)
    return render(request, 'employees/detail.html', {'emp': emp})


@rh_required
def employe_create(request):
    user_form = UtilisateurCreateForm(request.POST or None)
    emp_form  = EmployeForm(request.POST or None)
    if request.method == 'POST' and user_form.is_valid() and emp_form.is_valid():
        user = user_form.save()
        emp  = emp_form.save(commit=False)
        emp.utilisateur = user
        emp.save()
        messages.success(request, f"Employe {emp} cree avec succes.")
        return redirect('employees:list')
    return render(request, 'employees/form.html', {
        'user_form': user_form, 'emp_form': emp_form, 'titre': 'Nouvel employe'
    })


@rh_required
def employe_edit(request, pk):
    emp = get_object_or_404(Employe, pk=pk)
    emp_form = EmployeForm(request.POST or None, instance=emp)
    if request.method == 'POST' and emp_form.is_valid():
        emp_form.save()
        messages.success(request, "Fiche mise a jour.")
        return redirect('employees:detail', pk=pk)
    return render(request, 'employees/form.html', {
        'emp_form': emp_form, 'emp': emp, 'titre': 'Modifier employe'
    })


@rh_required
def employe_delete(request, pk):
    emp = get_object_or_404(Employe, pk=pk)
    if request.method == 'POST':
        emp.utilisateur.delete()
        messages.success(request, "Employe supprime.")
        return redirect('employees:list')
    return render(request, 'employees/confirm_delete.html', {'emp': emp})


# ── Services ──────────────────────────────────────────────────────────────────

@rh_required
def service_list(request):
    return render(request, 'employees/services.html', {
        'services': Service.objects.prefetch_related('employes')
    })


@rh_required
def service_create(request):
    form = ServiceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Service cree.")
        return redirect('employees:services')
    return render(request, 'employees/service_form.html', {'form': form, 'titre': 'Nouveau service'})


@rh_required
def service_edit(request, pk):
    svc = get_object_or_404(Service, pk=pk)
    form = ServiceForm(request.POST or None, instance=svc)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Service mis a jour.")
        return redirect('employees:services')
    return render(request, 'employees/service_form.html', {'form': form, 'titre': 'Modifier service'})


@login_required
def export_employes_excel(request):
    if not request.user.can_manage:
        return redirect('employees:list')
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Employés AlphaTech"
    ws.append(["Matricule", "Nom", "Prénom", "Service", "Poste", "Date embauche", "Ancienneté", "Statut"])
    for emp in Employe.objects.select_related('service', 'poste', 'utilisateur'):
        ws.append([
            emp.matricule,
            emp.utilisateur.last_name,
            emp.utilisateur.first_name,
            str(emp.service),
            str(emp.poste),
            str(emp.date_embauche),
            f"{emp.anciennete} an(s)",
            emp.get_statut_display(),
        ])
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="employes_alphatech.xlsx"'
    wb.save(response)
    return response
