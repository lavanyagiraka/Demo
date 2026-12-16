from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm
from .models import Student


def student_diary(request):
    return render(request, 'tasks/game.html')


def student_list(request):
    search_query = request.GET.get('search', '').strip()
    students = Student.objects.all()

    if search_query:
        students = students.filter(
            Q(name__icontains=search_query)
            | Q(roll_no__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(course__icontains=search_query)
        )

    return render(request, 'students/list.html', {
        'students': students,
        'search_query': search_query,
    })


def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully.')
            return redirect('student_list')
    else:
        form = StudentForm()

    return render(request, 'students/add_student.html', {
        'form': form,
        'page_title': 'Add Student',
    })


def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)

    return render(request, 'students/add_student.html', {
        'form': form,
        'student': student,
        'page_title': 'Edit Student',
    })


def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully.')
        return redirect('student_list')

    return render(request, 'students/delete_student.html', {'student': student})