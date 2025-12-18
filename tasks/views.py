from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Count

from .models import Task, TaskCategory, TaskSolution, UserProgressTasks, TaskTestCase
from .forms import CodeSubmissionForm


def task_list(request):
    categories = TaskCategory.objects.prefetch_related('task_set').all()

    # Статистика прогресса для авторизованных пользователей
    user_progress = {}
    if request.user.is_authenticated:
        progress = UserProgressTasks.objects.filter(user=request.user)
        user_progress = {p.task_id: p for p in progress}

    return render(request, 'tasks/task_list.html', {
        'categories': categories,
        'user_progress': user_progress,
        'active_tab': 'tasks'
    })


@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id, is_active=True)

    # Получаем прогресс пользователя
    user_progress, created = UserProgressTasks.objects.get_or_create(
        user=request.user,
        task=task
    )

    # Получаем видимые тест кейсы
    visible_test_cases = task.test_cases.filter(is_visible=True)

    # Получаем историю решений
    solutions = TaskSolution.objects.filter(user=request.user, task=task).order_by('-submitted_at')[:10]

    if request.method == 'POST':
        form = CodeSubmissionForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['code']

            # Создаем запись решения
            solution = TaskSolution.objects.create(
                user=request.user,
                task=task,
                code=code,
                attempts=user_progress.attempts_count + 1
            )

            # Обновляем прогресс
            user_progress.attempts_count += 1
            user_progress.save()

            # Запускаем проверку
            result = check_solution(task, code)

            # Обновляем решение с результатами
            solution.is_correct = result['is_correct']
            solution.execution_time = result.get('execution_time')
            solution.memory_used = result.get('memory_used')
            solution.save()

            # Если решение правильное, обновляем прогресс
            if result['is_correct'] and not user_progress.is_solved:
                user_progress.is_solved = True
                user_progress.best_solution = solution
                user_progress.solved_at = timezone.now()
                user_progress.save()

            return render(request, 'tasks/task_result.html', {
                'task': task,
                'solution': solution,
                'result': result,
                'user_progress': user_progress,
                'active_tab': 'tasks'
            })
    else:
        form = CodeSubmissionForm(initial={'code': task.initial_code})

    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'form': form,
        'user_progress': user_progress,
        'visible_test_cases': visible_test_cases,
        'solutions': solutions,
        'active_tab': 'tasks'
    })


def check_solution(task, user_code):
    """
    Проверяет решение задачи
    В реальной системе здесь должна быть полноценная система исполнения кода
    """
    try:
        # Временная реализация - проверяем совпадение с решением
        # В реальном проекте нужно использовать безопасное исполнение кода
        user_code_clean = user_code.strip()
        solution_clean = task.solution_code.strip()

        # Упрощенная проверка - сравниваем нормализованный код
        is_correct = normalize_code(user_code_clean) == normalize_code(solution_clean)

        return {
            'is_correct': is_correct,
            'message': 'Решение правильное!' if is_correct else 'Решение содержит ошибки',
            'execution_time': 100,  # Заглушка
            'memory_used': 1024,  # Заглушка
            'test_results': [
                {'test_case': f'Тест {i + 1}', 'passed': is_correct, 'message': 'OK' if is_correct else 'Failed'}
                for i in range(3)
            ]
        }

    except Exception as e:
        return {
            'is_correct': False,
            'message': f'Ошибка выполнения: {str(e)}',
            'execution_time': None,
            'memory_used': None,
            'test_results': []
        }


def normalize_code(code):
    """Нормализует код для сравнения (убирает лишние пробелы, комментарии)"""
    lines = code.split('\n')
    cleaned_lines = []
    for line in lines:
        # Убираем комментарии
        if '//' in line:
            line = line.split('//')[0]
        line = line.strip()
        if line:
            cleaned_lines.append(line)
    return '\n'.join(cleaned_lines)


@login_required
def task_solutions(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    solutions = TaskSolution.objects.filter(user=request.user, task=task).order_by('-submitted_at')

    return render(request, 'tasks/task_solutions.html', {
        'task': task,
        'solutions': solutions,
        'active_tab': 'tasks'
    })


@login_required
def user_tasks_statistics(request):
    # Общая статистика
    total_tasks = Task.objects.filter(is_active=True).count()
    solved_tasks = UserProgressTasks.objects.filter(user=request.user, is_solved=True).count()
    attempts_count = UserProgressTasks.objects.filter(user=request.user).aggregate(
        total_attempts=Count('attempts_count')
    )['total_attempts'] or 0

    # Статистика по сложности
    difficulty_stats = []
    for difficulty in ['easy', 'medium', 'hard']:
        total = Task.objects.filter(is_active=True, difficulty=difficulty).count()
        solved = UserProgressTasks.objects.filter(
            user=request.user,
            is_solved=True,
            task__difficulty=difficulty
        ).count()
        difficulty_stats.append({
            'difficulty': difficulty,
            'total': total,
            'solved': solved,
            'percentage': (solved / total * 100) if total > 0 else 0
        })

    # Недавно решенные задачи
    recently_solved = UserProgressTasks.objects.filter(
        user=request.user,
        is_solved=True
    ).select_related('task').order_by('-solved_at')[:10]

    return render(request, 'tasks/user_statistics.html', {
        'total_tasks': total_tasks,
        'solved_tasks': solved_tasks,
        'attempts_count': attempts_count,
        'difficulty_stats': difficulty_stats,
        'recently_solved': recently_solved,
        'active_tab': 'tasks'
    })