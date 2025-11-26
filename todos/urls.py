from django.urls import path
from . import views

urlpatterns = [
    path('', views.TaskListView.as_view(), name='task-list'),
    path('create/', views.TaskCreateView.as_view(), name='task-create'),
    path('update/<int:pk>/', views.TaskUpdateView.as_view(), name='task-update'),
    path('delete/<int:pk>/', views.TaskDeleteView.as_view(), name='task-delete'),
    path('complete/<int:pk>/', views.task_complete, name='task-complete'),
    path('uncomplete/<int:pk>/', views.task_uncomplete, name='task-uncomplete'),
    path('move-up/<int:pk>/', views.task_move_up, name='task-move-up'),
    path('move-down/<int:pk>/', views.task_move_down, name='task-move-down'),
]
