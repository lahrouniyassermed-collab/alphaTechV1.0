from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import LoginForm, ProfilForm, PasswordChangeForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, f"Bienvenue, {form.get_user().get_full_name()} !")
        return redirect(request.GET.get('next', 'dashboard:index'))
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez ete deconnecte.")
    return redirect('accounts:login')


@login_required
def profil_view(request):
    form = ProfilForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profil mis a jour avec succes.")
        return redirect('accounts:profil')
    return render(request, 'accounts/profil.html', {'form': form})


@login_required
def password_change_view(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        update_session_auth_hash(request, form.user)  # Garde l'utilisateur connecté
        messages.success(request, "Votre mot de passe a ete change avec succes.")
        return redirect('accounts:profil')
    return render(request, 'accounts/password_change.html', {'form': form})
