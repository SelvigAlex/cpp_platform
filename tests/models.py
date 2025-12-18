from django.db import models
from django.contrib.auth.models import User

class TestCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")
    description = models.TextField(verbose_name="Описание")
    order = models.IntegerField(default=0, verbose_name="Порядок")
    
    class Meta:
        verbose_name = "Категория тестов"
        verbose_name_plural = "Категории тестов"
        ordering = ['order']
    
    def __str__(self):
        return self.name

class Test(models.Model):
    DIFFICULTY_LEVELS = [
        ('beginner', 'Начальный'),
        ('intermediate', 'Средний'),
        ('advanced', 'Продвинутый'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Название теста")
    description = models.TextField(verbose_name="Описание")
    category = models.ForeignKey(TestCategory, on_delete=models.CASCADE, verbose_name="Категория")
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS, verbose_name="Сложность")
    time_limit = models.IntegerField(default=30, verbose_name="Лимит времени (минуты)")
    questions_count = models.IntegerField(default=10, verbose_name="Количество вопросов")
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Тест"
        verbose_name_plural = "Тесты"
        ordering = ['category', 'difficulty']
    
    def __str__(self):
        return self.title

class Question(models.Model):
    QUESTION_TYPES = [
        ('single', 'Один вариант'),
        ('multiple', 'Несколько вариантов'),
        ('code', 'Код'),
    ]
    
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField(verbose_name="Текст вопроса")
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, verbose_name="Тип вопроса")
    code_snippet = models.TextField(blank=True, null=True, verbose_name="Фрагмент кода")
    explanation = models.TextField(blank=True, null=True, verbose_name="Объяснение")
    order = models.IntegerField(default=0, verbose_name="Порядок")
    
    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ['order']
    
    def __str__(self):
        return f"{self.test.title} - Вопрос {self.order}"

class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    answer_text = models.TextField(verbose_name="Текст ответа")
    is_correct = models.BooleanField(default=False, verbose_name="Правильный ответ")
    order = models.IntegerField(default=0, verbose_name="Порядок")
    
    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
        ordering = ['order']
    
    def __str__(self):
        return f"{self.question} - Ответ {self.order}"

class TestAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    test = models.ForeignKey(Test, on_delete=models.CASCADE, verbose_name="Тест")
    score = models.IntegerField(default=0, verbose_name="Баллы")
    max_score = models.IntegerField(default=0, verbose_name="Максимальный балл")
    percentage = models.FloatField(default=0, verbose_name="Процент")
    started_at = models.DateTimeField(auto_now_add=True, verbose_name="Начало")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="Завершение")
    is_completed = models.BooleanField(default=False, verbose_name="Завершен")
    time_spent = models.IntegerField(default=0, verbose_name="Затраченное время (секунды)")
    
    class Meta:
        verbose_name = "Попытка теста"
        verbose_name_plural = "Попытки тестов"
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.test.title}"

class UserAnswer(models.Model):
    attempt = models.ForeignKey(TestAttempt, on_delete=models.CASCADE, related_name='user_answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Вопрос")
    selected_answers = models.ManyToManyField(Answer, verbose_name="Выбранные ответы")
    is_correct = models.BooleanField(default=False, verbose_name="Правильно")
    
    class Meta:
        verbose_name = "Ответ пользователя"
        verbose_name_plural = "Ответы пользователей"
    
    def __str__(self):
        return f"{self.attempt} - {self.question}"