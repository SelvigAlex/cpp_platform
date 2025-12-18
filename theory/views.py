from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Module, TheoryMaterial, UserProgress

def theory_list(request):
    modules = Module.objects.all()
    
    # Получаем прогресс для авторизованного пользователя
    user_progress = {}
    if request.user.is_authenticated:
        progress_entries = UserProgress.objects.filter(user=request.user)
        user_progress = {entry.module_id: entry for entry in progress_entries}
    
    context = {
        'modules': modules,
        'user_progress': user_progress,
    }
    return render(request, 'theory/theory_list.html', context)

def theory_detail(request, material_id):
    material = get_object_or_404(TheoryMaterial, id=material_id)
    
    # Отмечаем как прочитанное для авторизованного пользователя
    if request.user.is_authenticated:
        progress, created = UserProgress.objects.get_or_create(
            user=request.user,
            module=material.module
        )
        if not progress.theory_read:
            progress.theory_read = True
            progress.save()
    
    return render(request, 'theory/theory_detail.html', {'material': material})