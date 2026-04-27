from django.urls import path
from . import views

app_name = 'contracts'

urlpatterns = [
    path('',                              views.contrat_list,          name='list'),
    path('<int:pk>/',                     views.contrat_detail,        name='detail'),
    path('create/',                       views.contrat_create,        name='create'),
    path('<int:pk>/edit/',                views.contrat_edit,          name='edit'),
    path('<int:pk>/pdf/',                 views.contrat_pdf,           name='pdf'),
    path('<int:pk>/statut/<str:statut>/', views.contrat_changer_statut, name='changer_statut'),
]
