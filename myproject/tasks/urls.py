from django.urls import path
from . import views

urlpatterns = [
    path('', views.notes, name='notes'),
    path('category/', views.category, name='category'),
    path('category/', views.category, name='category'),
    path('tasks/', views.home, name='tasks-home'),
]