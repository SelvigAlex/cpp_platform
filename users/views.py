from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, CustomAuthenticationForm
from tests.models import TestAttempt
from django.db.models import Avg, Max, Sum

# Tasks statistics
from tasks.models import UserProgressTasks, Task

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def profile_view(request):
    # Получаем статистику тестов
    test_attempts = TestAttempt.objects.filter(user=request.user, is_completed=True).select_related('test')
    
    total_tests = test_attempts.count()
    average_score = test_attempts.aggregate(avg=Avg('percentage'))['avg'] or 0
    best_score = test_attempts.aggregate(max=Max('percentage'))['max'] or 0
    
    # Последние 5 попыток
    recent_attempts = test_attempts.order_by('-completed_at')[:5]
    # --- Tasks statistics for profile ---
    total_tasks = Task.objects.filter(is_active=True).count()
    solved_tasks = UserProgressTasks.objects.filter(user=request.user, is_solved=True).count()
    attempts_count = UserProgressTasks.objects.filter(user=request.user).aggregate(
        total_attempts=Sum('attempts_count')
    )['total_attempts'] or 0

    # Recently solved tasks (last 5)
    recently_solved_tasks = UserProgressTasks.objects.filter(
        user=request.user,
        is_solved=True
    ).select_related('task').order_by('-solved_at')[:5]

    return render(request, 'users/profile.html', {
        'user': request.user,
        'total_tests': total_tests,
        'average_score': round(average_score, 1),
        'best_score': round(best_score, 1),
        'recent_attempts': recent_attempts,
        # tasks
        'total_tasks': total_tasks,
        'solved_tasks': solved_tasks,
        'attempts_count': attempts_count,
        'recently_solved_tasks': recently_solved_tasks,
    })