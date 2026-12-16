from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse


class NotesPageTests(SimpleTestCase):
    def test_notes_page_is_available_with_all_subjects(self):
        response = self.client.get(reverse('notes'))

        self.assertEqual(response.status_code, 200)
        for subject in (
            'Introduction to C',
            'Python',
            'Computer Networks',
            'Database Management Systems',
            'AI &amp; Machine Learning',
            'Discrete Mathematics',
        ):
            self.assertContains(response, subject)

    def test_each_subject_pdf_exists_and_is_a_pdf(self):
        pdf_directory = Path(settings.BASE_DIR) / 'tasks' / 'static' / 'tasks' / 'pdfs'
        pdf_names = (
            'introduction-to-c.pdf',
            'python-fundamentals.pdf',
            'computer-networks.pdf',
            'dbms-essentials.pdf',
            'ai-machine-learning.pdf',
            'discrete-mathematics.pdf',
        )

        for pdf_name in pdf_names:
            with self.subTest(pdf=pdf_name):
                pdf_path = pdf_directory / pdf_name
                self.assertTrue(pdf_path.is_file())
                self.assertEqual(pdf_path.read_bytes()[:5], b'%PDF-')
