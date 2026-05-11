from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, get_object_or_404

from .models import JournalActivite


@staff_member_required
def journal_list(request):
    """Vue pour afficher la liste des journaux d'activité."""
    journaux = JournalActivite.objects.select_related('utilisateur').all()
    return render(request, 'audit/journal_list.html', {'journaux': journaux})


@staff_member_required
def journal_detail(request, pk):
    """Vue pour afficher le détail d'un journal d'activité."""
    journal = get_object_or_404(JournalActivite, pk=pk)
    return render(request, 'audit/journal_detail.html', {'journal': journal})
