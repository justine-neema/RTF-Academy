import json
import tempfile

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.courses.models import Course, Module, Lesson
from apps.courses.utils import (
    get_locked_modules,
    calculate_progress,
    is_course_complete,
)
from apps.progress.models import LessonCompletion, QuizAttempt
from apps.quizzes.models import AnswerChoice, Question, Quiz
from apps.users.models import UserProfile


class CourseLockingTests(TestCase):
    def setUp(self):
        self.student = UserProfile.objects.create_user(
            email='lockstudent@example.com', full_name='Lock Student', password='testpass123'
        )
        self.course = Course.objects.create(title='Locked Course', is_published=True)
        self.module_one = Module.objects.create(course=self.course, title='One', sequence_order=1)
        self.module_two = Module.objects.create(course=self.course, title='Two', sequence_order=2)
        self.lesson_one = Lesson.objects.create(module=self.module_one, title='Lesson 1', sequence_order=1)

    def test_module_one_unlocked_and_module_two_locked_until_completion(self):
        locked = get_locked_modules(self.student, self.course)
        self.assertNotIn(self.module_one.id, locked)
        self.assertIn(self.module_two.id, locked)

        LessonCompletion.objects.create(student=self.student, lesson=self.lesson_one)
        locked = get_locked_modules(self.student, self.course)
        self.assertNotIn(self.module_one.id, locked)
        self.assertNotIn(self.module_two.id, locked)

    def test_progress_calculation_and_completion(self):
        lesson_two = Lesson.objects.create(module=self.module_two, title='Lesson 2', sequence_order=1)

        quiz = Quiz.objects.create(module=self.module_two, title='Final Quiz', passing_threshold=70)

        self.assertEqual(calculate_progress(self.student, self.course), 0)
        self.assertFalse(is_course_complete(self.student, self.course))

        LessonCompletion.objects.create(student=self.student, lesson=self.lesson_one)
        self.assertEqual(calculate_progress(self.student, self.course), 33)
        self.assertFalse(is_course_complete(self.student, self.course))

        LessonCompletion.objects.create(student=self.student, lesson=lesson_two)
        self.assertEqual(calculate_progress(self.student, self.course), 66)
        self.assertFalse(is_course_complete(self.student, self.course))

        QuizAttempt.objects.create(student=self.student, quiz=quiz, score=100, passed=True)
        self.assertEqual(calculate_progress(self.student, self.course), 100)
        self.assertTrue(is_course_complete(self.student, self.course))


class CourseUrlTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(title='URL Course', is_published=True)
        self.module = Module.objects.create(course=self.course, title='URL Module', sequence_order=1)
        self.lesson = Lesson.objects.create(module=self.module, title='URL Lesson', sequence_order=1)

    def test_course_urls_reverse(self):
        self.assertEqual(reverse('course-detail', kwargs={'pk': self.course.pk}), f'/api/courses/{self.course.pk}/')
        self.assertEqual(reverse('module-detail', kwargs={'pk': self.module.pk}), f'/api/courses/modules/{self.module.pk}/')
        self.assertEqual(reverse('lesson-detail', kwargs={'pk': self.lesson.pk}), f'/api/courses/lessons/{self.lesson.pk}/')


class SeedRealCoursesTests(TestCase):
    def _write_fixture(self):
        fixture = {
            'courses': [{
                'title': 'Seed Test Course',
                'description': 'Test seed fixture',
                'is_published': True,
                'modules': [{
                    'title': 'Seed Module',
                    'sequence_order': 1,
                    'lessons': [{
                        'title': 'Seed Lesson',
                        'text_content': 'Lesson text',
                        'sequence_order': 1,
                        'estimated_minutes': 15,
                    }],
                    'quiz': {
                        'title': 'Seed Quiz',
                        'passing_threshold': 70,
                        'questions': [{
                            'question_text': 'Is this seeded?',
                            'choices': [
                                {'choice_text': 'Yes', 'is_correct': True},
                                {'choice_text': 'No', 'is_correct': False},
                            ],
                        }],
                    },
                }],
            }],
        }
        temp = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        json.dump(fixture, temp)
        temp.close()
        self.addCleanup(lambda: __import__('os').unlink(temp.name))
        return temp.name

    def test_seed_import_skip_and_force_recreate(self):
        fixture = self._write_fixture()

        call_command('seed_real_courses', json=fixture)
        self.assertEqual(Course.objects.count(), 1)
        self.assertEqual(Module.objects.count(), 1)
        self.assertEqual(Lesson.objects.count(), 1)
        self.assertEqual(Quiz.objects.count(), 1)
        self.assertEqual(Question.objects.count(), 1)
        self.assertEqual(AnswerChoice.objects.count(), 2)

        call_command('seed_real_courses', json=fixture)
        self.assertEqual(Course.objects.count(), 1)

        call_command('seed_real_courses', json=fixture, force=True)
        self.assertEqual(Course.objects.count(), 1)
        self.assertEqual(Module.objects.count(), 1)
        self.assertEqual(Lesson.objects.count(), 1)
