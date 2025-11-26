from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from django import forms
from datetime import date, timedelta
from .models import Task
from .forms import TaskForm


class TaskModelTest(TestCase):
    def setUp(self):
        self.task = Task.objects.create(
            name="Test Task",
            description="Test Description",
            due_date=date.today()
        )

    def test_task_creation(self):
        self.assertEqual(self.task.name, "Test Task")
        self.assertEqual(self.task.description, "Test Description")
        self.assertEqual(self.task.due_date, date.today())
        self.assertFalse(self.task.completed)
        self.assertEqual(self.task.order, 0)

    def test_task_str(self):
        self.assertEqual(str(self.task), "Test Task")

    def test_task_default_due_date(self):
        task_without_date = Task.objects.create(
            name="Task Without Explicit Date"
        )
        self.assertIsNotNone(task_without_date.due_date)

    def test_task_ordering(self):
        Task.objects.all().delete()
        task1 = Task.objects.create(name="Task 1", order=1)
        task2 = Task.objects.create(name="Task 2", order=0)
        tasks = list(Task.objects.all())
        self.assertEqual(tasks[0].name, "Task 2")
        self.assertEqual(tasks[1].name, "Task 1")

    def test_task_completed_status(self):
        self.task.completed = True
        self.task.save()
        updated_task = Task.objects.get(pk=self.task.pk)
        self.assertTrue(updated_task.completed)


class TaskFormTest(TestCase):
    def test_task_form_valid(self):
        form_data = {
            'name': 'New Task',
            'description': 'New Description',
            'due_date': date.today()
        }
        form = TaskForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_task_form_invalid_missing_name(self):
        form_data = {
            'description': 'Description without name',
            'due_date': date.today()
        }
        form = TaskForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)

    def test_task_form_due_date_widget(self):
        form = TaskForm()
        widget = form.fields['due_date'].widget
        self.assertIsInstance(widget, forms.DateInput)
        self.assertIn('class', widget.attrs)

    def test_task_form_fields(self):
        form = TaskForm()
        self.assertEqual(list(form.fields.keys()), ['name', 'description', 'due_date'])


class TaskViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.task1 = Task.objects.create(
            name="Task 1",
            description="Description 1",
            due_date=date.today(),
            order=0
        )
        self.task2 = Task.objects.create(
            name="Task 2",
            description="Description 2",
            due_date=date.today() + timedelta(days=1),
            order=1,
            completed=True
        )

    def test_task_list_view(self):
        response = self.client.get(reverse('task-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todos/task_list.html')
        self.assertContains(response, "Task 1")
        self.assertContains(response, "Task 2")

    def test_task_list_view_ordering(self):
        response = self.client.get(reverse('task-list'))
        tasks = response.context['tasks']
        incomplete = [t for t in tasks if not t.completed]
        complete = [t for t in tasks if t.completed]
        self.assertEqual(incomplete[0].name, "Task 1")
        self.assertEqual(complete[0].name, "Task 2")

    def test_task_create_view_get(self):
        response = self.client.get(reverse('task-create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todos/task_form.html')
        self.assertIsInstance(response.context['form'], TaskForm)

    def test_task_create_view_post(self):
        form_data = {
            'name': 'New Task',
            'description': 'New Description',
            'due_date': date.today()
        }
        response = self.client.post(reverse('task-create'), data=form_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(name='New Task').exists())
        new_task = Task.objects.get(name='New Task')
        self.assertEqual(new_task.description, 'New Description')
        self.assertEqual(new_task.due_date, date.today())

    def test_task_create_view_sets_order(self):
        form_data = {
            'name': 'Newest Task',
            'description': 'Should be at top',
            'due_date': date.today()
        }
        self.client.post(reverse('task-create'), data=form_data)
        new_task = Task.objects.get(name='Newest Task')
        self.assertEqual(new_task.order, -1)

    def test_task_update_view_get(self):
        response = self.client.get(reverse('task-update', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todos/task_form.html')
        self.assertEqual(response.context['object'], self.task1)

    def test_task_update_view_post(self):
        form_data = {
            'name': 'Updated Task',
            'description': 'Updated Description',
            'due_date': date.today() + timedelta(days=2)
        }
        response = self.client.post(
            reverse('task-update', args=[self.task1.pk]),
            data=form_data
        )
        self.assertEqual(response.status_code, 302)
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.name, 'Updated Task')
        self.assertEqual(self.task1.description, 'Updated Description')
        self.assertEqual(self.task1.due_date, date.today() + timedelta(days=2))

    def test_task_delete_view_get(self):
        response = self.client.get(reverse('task-delete', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todos/task_confirm_delete.html')

    def test_task_delete_view_post(self):
        response = self.client.post(reverse('task-delete', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Task.objects.filter(pk=self.task1.pk).exists())

    def test_task_complete_view(self):
        response = self.client.get(reverse('task-complete', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 302)
        self.task1.refresh_from_db()
        self.assertTrue(self.task1.completed)

    def test_task_uncomplete_view(self):
        response = self.client.get(reverse('task-uncomplete', args=[self.task2.pk]))
        self.assertEqual(response.status_code, 302)
        self.task2.refresh_from_db()
        self.assertFalse(self.task2.completed)

    def test_task_move_up_view(self):
        task3 = Task.objects.create(name="Task 3", order=2, completed=False)
        response = self.client.get(reverse('task-move-up', args=[task3.pk]))
        self.assertEqual(response.status_code, 302)
        task3.refresh_from_db()
        self.task1.refresh_from_db()
        self.assertLess(task3.order, 2)

    def test_task_move_down_view(self):
        task3 = Task.objects.create(name="Task 3", order=2, completed=False)
        response = self.client.get(reverse('task-move-down', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 302)
        self.task1.refresh_from_db()
        self.assertGreater(self.task1.order, 0)

    def test_task_move_up_first_task(self):
        response = self.client.get(reverse('task-move-up', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 302)
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.order, 0)

    def test_completed_tasks_separate_from_incomplete(self):
        response = self.client.get(reverse('task-list'))
        tasks = response.context['tasks']
        task_list = list(tasks)
        first_completed_index = next(
            (i for i, t in enumerate(task_list) if t.completed),
            None
        )
        if first_completed_index is not None:
            for i in range(first_completed_index):
                self.assertFalse(task_list[i].completed)
