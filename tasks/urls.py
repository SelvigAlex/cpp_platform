from django.urls import path
from . import views

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('<int:task_id>/', views.task_detail, name='task_detail'),
    path('<int:task_id>/solutions/', views.task_solutions, name='task_solutions'),
    path('statistics/', views.user_tasks_statistics, name='user_tasks_statistics'),
]