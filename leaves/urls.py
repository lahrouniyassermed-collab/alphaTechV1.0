from django.urls import path
from . import views

app_name = 'leaves'

urlpatterns = [
    path('',                  views.conge_list,    name='list'),
    path('create/',           views.conge_create,  name='create'),
    path('<int:pk>/',         views.conge_detail,  name='detail'),
    path('<int:pk>/approuver/', views.conge_approuver, name='approuver'),
    path('<int:pk>/refuser/',   views.conge_refuser,   name='refuser'),
    path('<int:pk>/annuler/',   views.conge_annuler,   name='annuler'),
]
