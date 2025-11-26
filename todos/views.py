from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.db import models
from .models import Task
from .forms import TaskForm


class TaskListView(ListView):
    model = Task
    template_name = 'todos/task_list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        # Get incomplete tasks ordered by order field
        incomplete = Task.objects.filter(completed=False).order_by('order', '-created_at')
        # Get complete tasks
        complete = Task.objects.filter(completed=True).order_by('order', '-created_at')
        # Combine them (incomplete first, then complete)
        return list(incomplete) + list(complete)


class TaskCreateView(CreateView):
    model = Task
    template_name = 'todos/task_form.html'
    form_class = TaskForm
    success_url = reverse_lazy('task-list')

    def form_valid(self, form):
        # Set order to the lowest order - 1 to place new tasks at the top
        min_order = Task.objects.filter(completed=False).aggregate(
            min_order=models.Min('order')
        )['min_order']
        form.instance.order = (min_order - 1) if min_order is not None else 0
        return super().form_valid(form)


class TaskUpdateView(UpdateView):
    model = Task
    template_name = 'todos/task_form.html'
    form_class = TaskForm
    success_url = reverse_lazy('task-list')


class TaskDeleteView(DeleteView):
    model = Task
    template_name = 'todos/task_confirm_delete.html'
    success_url = reverse_lazy('task-list')


def task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.completed = True
    # Move to the end of completed tasks
    max_order = Task.objects.filter(completed=True).aggregate(
        max_order=models.Max('order')
    )['max_order']
    task.order = (max_order or 0) + 1
    task.save()
    return redirect('task-list')


def task_uncomplete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.completed = False
    # Move to the end of incomplete tasks
    max_order = Task.objects.filter(completed=False).aggregate(
        max_order=models.Max('order')
    )['max_order']
    task.order = (max_order or 0) + 1
    task.save()
    return redirect('task-list')


def task_move_up(request, pk):
    task = get_object_or_404(Task, pk=pk)
    # Get tasks with same completed status
    tasks = Task.objects.filter(completed=task.completed).order_by('order', '-created_at')
    task_list = list(tasks)

    try:
        current_index = task_list.index(task)
        if current_index > 0:
            # Swap order with previous task
            prev_task = task_list[current_index - 1]
            task.order, prev_task.order = prev_task.order, task.order
            task.save()
            prev_task.save()
    except (ValueError, IndexError):
        pass

    return redirect('task-list')


def task_move_down(request, pk):
    task = get_object_or_404(Task, pk=pk)
    # Get tasks with same completed status
    tasks = Task.objects.filter(completed=task.completed).order_by('order', '-created_at')
    task_list = list(tasks)

    try:
        current_index = task_list.index(task)
        if current_index < len(task_list) - 1:
            # Swap order with next task
            next_task = task_list[current_index + 1]
            task.order, next_task.order = next_task.order, task.order
            task.save()
            next_task.save()
    except (ValueError, IndexError):
        pass

    return redirect('task-list')
