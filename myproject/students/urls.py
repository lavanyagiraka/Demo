from django.urls import path

from . import views

urlpatterns = [
    path('', views.student_list, name='student_list'),
    path('diary/', views.student_diary, name='student_diary'),
    path('students/add/', views.add_student, name='add_student'),
    path('students/<int:pk>/edit/', views.edit_student, name='edit_student'),
    path('students/<int:pk>/delete/', views.delete_student, name='delete_student'),
]
