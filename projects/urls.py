from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('projects/create/', views.create_project, name='create_project'),
    path('projects/<int:pk>/', views.project_detail, name='project_detail'),
    path('projects/<int:project_pk>/tasks/create/', views.create_task, name='create_task'),
    path('tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('tasks/<int:pk>/edit/', views.edit_task, name='edit_task'), 
    path('tasks/<int:pk>/done/', views.mark_task_done, name='mark_task_done'),
    path('tasks/<int:pk>/delete/', views.delete_task, name='delete_task'),
    path('projects/<int:project_pk>/comments/add/', views.add_comment, name='add_comment'),
    path('projects/<int:project_pk>/tasks/<int:task_pk>/comments/add/', views.add_comment, name='add_task_comment'),
    path('notifications/open/', views.open_notifications, name='open_notifications'),
    path('notifications/mark-read/', views.mark_notifications_read, name='mark_notifications_read'),
    path('tasks/update_status/', views.update_task_status, name='update_task_status'),
]
