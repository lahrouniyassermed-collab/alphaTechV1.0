from django.urls import Resolver404, resolve

from .models import JournalActivite


class AuditMiddleware:
    """Middleware pour journaliser les actions des utilisateurs authentifiés."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        self.log_activity(request, response)
        return response

    def log_activity(self, request, response):
        if request.method not in {'POST', 'PUT', 'PATCH', 'DELETE'}:
            return

        user = request.user if getattr(request, 'user', None) and request.user.is_authenticated else None
        if not user:
            return

        module = 'unknown'
        objet_id = None
        objet_repr = ''

        try:
            resolver_match = resolve(request.path_info)
            module = resolver_match.app_name or resolver_match.url_name or module
            objet_id = resolver_match.kwargs.get('pk') or resolver_match.kwargs.get('id')
            if objet_id is not None:
                objet_repr = str(objet_id)
        except Resolver404:
            pass

        JournalActivite.objects.create(
            utilisateur=user,
            action=f"{request.method} {request.path}",
            module=str(module)[:50],
            objet_id=objet_id,
            objet_repr=objet_repr,
            ip_address=self.get_ip_address(request),
        )

    @staticmethod
    def get_ip_address(request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')
