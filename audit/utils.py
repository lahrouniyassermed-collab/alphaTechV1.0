from accounts.models import Utilisateur
from django.urls import resolve, Resolver404

from .models import JournalActivite


def log_audit_action(request, action, module=None, objet_id=None, objet_repr=None):
    """Enregistre une action utilisateur dans le journal d'activité."""
    utilisateur = request.user if getattr(request, 'user', None) and request.user.is_authenticated else None
    if not utilisateur:
        return None

    module_name = module
    if not module_name:
        try:
            resolver_match = resolve(request.path_info)
            module_name = resolver_match.app_name or resolver_match.url_name
        except Resolver404:
            module_name = 'unknown'

    journal = JournalActivite.objects.create(
        utilisateur=utilisateur,
        action=action,
        module=str(module_name)[:50],
        objet_id=objet_id,
        objet_repr=str(objet_repr)[:200] if objet_repr is not None else '',
        ip_address=_get_ip_address(request),
    )
    return journal


def _get_ip_address(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')
