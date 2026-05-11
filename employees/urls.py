from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    path('',                    views.employe_list,   name='list'),
    path('<int:pk>/',           views.employe_detail, name='detail'),
    path('create/',             views.employe_create, name='create'),
    path('<int:pk>/edit/',      views.employe_edit,   name='edit'),
    path('<int:pk>/delete/',    views.employe_delete, name='delete'),
    path('services/',           views.service_list,   name='services'),
    path('services/create/',    views.service_create, name='service_create'),
    path('services/<int:pk>/edit/', views.service_edit, name='service_edit'),
    path('export/',             views.export_employes_excel, name='export'),
]
