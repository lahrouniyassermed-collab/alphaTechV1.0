from django.urls import path
from . import views

app_name = 'salaries'

urlpatterns = [
    path('',             views.salaire_list,  name='list'),
    path('create/',      views.salaire_create, name='create'),
    path('<int:pk>/edit/', views.salaire_edit, name='edit'),
    path('calcul/',      views.calcul_masse,  name='calcul'),
]
