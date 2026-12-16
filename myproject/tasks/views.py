from django.shortcuts import render
from .models import Task


def home(request):
    tasks = Task.objects.all()
    return render(request, 'tasks/home.html', {'tasks': tasks})


def notes(request):
    return render(request, 'tasks/notes.html')


def category(request):
    return render(request, 'tasks/category.html')