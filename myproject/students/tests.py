from django.test import TestCase
from django.urls import reverse

from .models import Student


class StudentCrudTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            name='Asha Kumar',
            roll_no=101,
            email='asha@example.com',
            course='Computer Science',
        )

    def test_student_list_page(self):
        response = self.client.get(reverse('student_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Asha Kumar')

    def test_student_diary_page(self):
        response = self.client.get(reverse('student_diary'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'My School Diary')
        self.assertContains(response, 'What did I learn?')
        self.assertContains(response, 'Games, sports')
        self.assertContains(response, 'Good habits I practised')
        self.assertContains(response, 'Extra activities at school')

    def test_add_student(self):
        response = self.client.post(reverse('add_student'), {
            'name': 'Ravi Patel',
            'roll_no': 102,
            'email': 'ravi@example.com',
            'course': 'Mathematics',
        })
        self.assertRedirects(response, reverse('student_list'))
        self.assertTrue(Student.objects.filter(name='Ravi Patel').exists())

    def test_edit_student(self):
        response = self.client.post(reverse('edit_student', args=[self.student.pk]), {
            'name': 'Asha Rao',
            'roll_no': 101,
            'email': 'asha@example.com',
            'course': 'Computer Science',
        })
        self.assertRedirects(response, reverse('student_list'))
        self.student.refresh_from_db()
        self.assertEqual(self.student.name, 'Asha Rao')

    def test_delete_student(self):
        response = self.client.post(reverse('delete_student', args=[self.student.pk]))
        self.assertRedirects(response, reverse('student_list'))
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())

    def test_search_student(self):
        response = self.client.get(reverse('student_list'), {'search': 'Asha'})
        self.assertContains(response, 'Asha Kumar')
