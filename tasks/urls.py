from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('',                          views.tache_list,          name='list'),
    path('create/',                   views.tache_create,        name='create'),
    path('<int:pk>/edit/',            views.tache_edit,          name='edit'),
    path('<int:pk>/statut/<str:statut>/', views.tache_changer_statut, name='changer_statut'),
]
