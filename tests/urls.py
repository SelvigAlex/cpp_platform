from django.urls import path
from . import views

urlpatterns = [
    path('', views.test_list, name='test_list'),
    path('<int:test_id>/', views.test_detail, name='test_detail'),
    path('attempt/<int:attempt_id>/', views.test_attempt, name='test_attempt'),
    path('complete/<int:attempt_id>/', views.test_complete, name='test_complete'),
    path('results/<int:attempt_id>/', views.test_results, name='test_results'),
    path('statistics/', views.user_statistics, name='user_statistics'),
]