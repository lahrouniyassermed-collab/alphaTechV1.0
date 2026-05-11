from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('employees/', include('employees.urls')),
    path('contracts/', include('contracts.urls')),
    path('leaves/', include('leaves.urls')),
    path('salaries/', include('salaries.urls')),
    path('tasks/', include('tasks.urls')),
    path('journal/', include('audit.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)