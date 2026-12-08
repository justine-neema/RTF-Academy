from django.test import TestCase
from django.urls import reverse

from apps.courses.models import Course, Module, Lesson
from apps.courses.utils import get_locked_modules
from apps.progress.models import LessonCompletion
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


class CourseUrlTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(title='URL Course', is_published=True)
        self.module = Module.objects.create(course=self.course, title='URL Module', sequence_order=1)
        self.lesson = Lesson.objects.create(module=self.module, title='URL Lesson', sequence_order=1)

    def test_course_urls_reverse(self):
        self.assertEqual(reverse('course-detail', kwargs={'pk': self.course.pk}), f'/api/courses/{self.course.pk}/')
        self.assertEqual(reverse('module-detail', kwargs={'pk': self.module.pk}), f'/api/courses/modules/{self.module.pk}/')
        self.assertEqual(reverse('lesson-detail', kwargs={'pk': self.lesson.pk}), f'/api/courses/lessons/{self.lesson.pk}/')
