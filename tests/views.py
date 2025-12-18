from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q, Avg, Max
import json

from .models import Test, TestCategory, TestAttempt, Question, Answer, UserAnswer
from .forms import TestStartForm, QuestionForm

def test_list(request):
    categories = TestCategory.objects.prefetch_related('test_set').all()
    return render(request, 'tests/test_list.html', {
        'categories': categories,
        'active_tab': 'tests'
    })

@login_required
def test_detail(request, test_id):
    test = get_object_or_404(Test, id=test_id, is_active=True)
    
    # Проверяем активные попытки
    active_attempt = TestAttempt.objects.filter(
        user=request.user,
        test=test,
        is_completed=False
    ).first()
    
    user_attempts = TestAttempt.objects.filter(
        user=request.user,
        test=test,
        is_completed=True
    ).order_by('-completed_at')[:5]
    
    if request.method == 'POST' and not active_attempt:
        # Создаем новую попытку с правильным max_score
        attempt = TestAttempt.objects.create(
            user=request.user,
            test=test,
            max_score=test.questions.count(),  # Используем фактическое количество вопросов
            score=0
        )
        return redirect('test_attempt', attempt_id=attempt.id)
    
    return render(request, 'tests/test_detail.html', {
        'test': test,
        'active_attempt': active_attempt,
        'user_attempts': user_attempts,
        'active_tab': 'tests'
    })

@login_required
def test_attempt(request, attempt_id):
    attempt = get_object_or_404(TestAttempt, id=attempt_id, user=request.user)
    
    if attempt.is_completed:
        return redirect('test_results', attempt_id=attempt.id)
    
    # Получаем текущий вопрос
    answered_questions = UserAnswer.objects.filter(attempt=attempt).values_list('question_id', flat=True)
    current_question = Question.objects.filter(test=attempt.test).exclude(id__in=answered_questions).first()
    
    if not current_question:
        # Все вопросы отвечены, завершаем тест
        return redirect('test_complete', attempt_id=attempt.id)
    
    if request.method == 'POST':
        # Создаем UserAnswer ДО обработки ответов
        user_answer = UserAnswer.objects.create(
            attempt=attempt,
            question=current_question,
            is_correct=False  # По умолчанию неправильно
        )
        
        if current_question.question_type in ['single', 'multiple']:
            # Получаем выбранные ответы из request.POST
            selected_answers = []
            
            if current_question.question_type == 'single':
                selected_answer_id = request.POST.get('answers')
                if selected_answer_id:
                    try:
                        selected_answer = Answer.objects.get(id=selected_answer_id)
                        selected_answers = [selected_answer]
                    except Answer.DoesNotExist:
                        selected_answers = []
            else:  # multiple
                selected_answer_ids = request.POST.getlist('answers')
                if selected_answer_ids:
                    selected_answers = Answer.objects.filter(id__in=selected_answer_ids)
            
            # Сохраняем выбранные ответы
            if selected_answers:
                user_answer.selected_answers.set(selected_answers)
                
                # Проверяем правильность ответа
                correct_answers = current_question.answers.filter(is_correct=True)
                
                # Для одиночного выбора: должен быть выбран один правильный ответ
                if current_question.question_type == 'single':
                    user_answer.is_correct = selected_answers[0].is_correct
                # Для множественного выбора: все правильные должны быть выбраны и только они
                else:
                    selected_answer_ids = [answer.id for answer in selected_answers]
                    correct_answer_ids = [answer.id for answer in correct_answers]
                    
                    user_answer.is_correct = (
                        set(selected_answer_ids) == set(correct_answer_ids) and 
                        len(selected_answers) == len(correct_answers)
                    )
                
                if user_answer.is_correct:
                    attempt.score += 1
            else:
                # Если ответы не выбраны, помечаем как неправильный
                user_answer.is_correct = False
            
        elif current_question.question_type == 'code':
            # Для кодовых вопросов
            code_answer = request.POST.get('code_answer', '').strip()
            if code_answer:
                # Создаем временный ответ для хранения кода
                temp_answer = Answer.objects.create(
                    question=current_question,
                    answer_text=code_answer,
                    is_correct=False
                )
                user_answer.selected_answers.add(temp_answer)
                # Для кодовых вопросов всегда считаем правильным (упрощенная логика)
                user_answer.is_correct = True
                attempt.score += 1
        
        # Сохраняем изменения
        user_answer.save()
        attempt.save()
        
        return redirect('test_attempt', attempt_id=attempt.id)
    
    # Прогресс
    total_questions = attempt.test.questions.count()
    answered_count = answered_questions.count()
    progress = (answered_count / total_questions) * 100 if total_questions > 0 else 0
    
    return render(request, 'tests/test_attempt.html', {
        'attempt': attempt,
        'question': current_question,
        'progress': progress,
        'answered_count': answered_count,
        'total_questions': total_questions,
        'active_tab': 'tests'
    })

@login_required
def test_complete(request, attempt_id):
    attempt = get_object_or_404(TestAttempt, id=attempt_id, user=request.user)
    
    if not attempt.is_completed:
        attempt.is_completed = True
        attempt.completed_at = timezone.now()
        
        # Пересчитываем процент на основе фактических ответов
        total_questions = attempt.test.questions.count()
        if total_questions > 0:
            attempt.percentage = (attempt.score / total_questions) * 100
        else:
            attempt.percentage = 0
            
        attempt.save()
    
    # Получаем ответы пользователя
    user_answers = UserAnswer.objects.filter(attempt=attempt).select_related('question')
    
    return render(request, 'tests/test_results.html', {
        'attempt': attempt,
        'user_answers': user_answers,
        'active_tab': 'tests'
    })

@login_required
def test_results(request, attempt_id):
    attempt = get_object_or_404(TestAttempt, id=attempt_id, user=request.user)
    user_answers = UserAnswer.objects.filter(attempt=attempt).select_related('question')
    
    return render(request, 'tests/test_results.html', {
        'attempt': attempt,
        'user_answers': user_answers,
        'active_tab': 'tests'
    })

@login_required
def user_statistics(request):
    attempts = TestAttempt.objects.filter(user=request.user, is_completed=True).select_related('test')
    
    total_tests = attempts.count()
    average_score = attempts.aggregate(avg=Avg('percentage'))['avg'] or 0
    best_score = attempts.aggregate(max=Max('percentage'))['max'] or 0
    
    return render(request, 'tests/statistics.html', {
        'attempts': attempts,
        'total_tests': total_tests,
        'average_score': round(average_score, 1),
        'best_score': round(best_score, 1),
        'active_tab': 'tests'
    })