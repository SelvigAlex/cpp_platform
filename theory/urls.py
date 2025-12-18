from django.urls import path
from .views import theory_list, theory_detail

urlpatterns = [
    path('', theory_list, name='theory_list'),
    path('material/<int:material_id>/', theory_detail, name='theory_detail'),
]