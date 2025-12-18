from django.contrib import admin
from .models import TaskCategory, Task, TaskTestCase, TaskSolution, UserProgressTasks

class TaskTestCaseInline(admin.TabularInline):
    model = TaskTestCase
    extra = 1

@admin.register(TaskCategory)
class TaskCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'order']
    list_editable = ['order']
    search_fields = ['name']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'difficulty', 'order', 'is_active']
    list_filter = ['category', 'difficulty', 'is_active']
    search_fields = ['title', 'description']
    list_editable = ['order', 'is_active']
    inlines = [TaskTestCaseInline]

@admin.register(TaskTestCase)
class TaskTestCaseAdmin(admin.ModelAdmin):
    list_display = ['task', 'is_visible', 'order']
    list_filter = ['task', 'is_visible']
    list_editable = ['is_visible', 'order']

@admin.register(TaskSolution)
class TaskSolutionAdmin(admin.ModelAdmin):
    list_display = ['user', 'task', 'is_correct', 'submitted_at']
    list_filter = ['is_correct', 'submitted_at']
    search_fields = ['user__username', 'task__title']
    readonly_fields = ['submitted_at']

@admin.register(UserProgressTasks)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'task', 'is_solved', 'attempts_count', 'solved_at']
    list_filter = ['is_solved', 'solved_at']
    search_fields = ['user__username', 'task__title']
    readonly_fields = ['solved_at']