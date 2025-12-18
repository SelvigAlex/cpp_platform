from django.contrib import admin
from .models import Module, TheoryMaterial, UserProgress

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['title', 'order_number']
    ordering = ['order_number']

@admin.register(TheoryMaterial)
class TheoryMaterialAdmin(admin.ModelAdmin):
    list_display = ['title', 'module', 'order_number']
    list_filter = ['module']
    ordering = ['module', 'order_number']

@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'module', 'theory_read', 'last_updated']
    list_filter = ['theory_read', 'module']