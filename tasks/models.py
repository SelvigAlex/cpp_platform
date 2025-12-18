from django.db import models
from django.contrib.auth.models import User


class TaskCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название категории")
    description = models.TextField(verbose_name="Описание")
    order = models.IntegerField(default=0, verbose_name="Порядок")

    class Meta:
        verbose_name = "Категория задач"
        verbose_name_plural = "Категории задач"
        ordering = ['order']

    def __str__(self):
        return self.name


class Task(models.Model):
    DIFFICULTY_LEVELS = [
        ('easy', 'Легкая'),
        ('medium', 'Средняя'),
        ('hard', 'Сложная'),
    ]

    title = models.CharField(max_length=200, verbose_name="Название задачи")
    description = models.TextField(verbose_name="Описание задачи")
    category = models.ForeignKey(TaskCategory, on_delete=models.CASCADE, verbose_name="Категория")
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS, verbose_name="Сложность")
    initial_code = models.TextField(verbose_name="Начальный код",
                                    help_text="Код, который видит пользователь при начале решения")
    solution_code = models.TextField(verbose_name="Решение", help_text="Правильное решение задачи")
    is_active = models.BooleanField(default=True, verbose_name="Активна")
    order = models.IntegerField(default=0, verbose_name="Порядок")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"
        ordering = ['category', 'order']

    def __str__(self):
        return self.title


class TaskTestCase(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='test_cases')
    input_data = models.TextField(verbose_name="Входные данные")
    expected_output = models.TextField(verbose_name="Ожидаемый вывод")
    is_visible = models.BooleanField(default=False, verbose_name="Видимый тест",
                                     help_text="Показывать ли тест пользователю")
    order = models.IntegerField(default=0, verbose_name="Порядок")

    class Meta:
        verbose_name = "Тест кейс"
        verbose_name_plural = "Тест кейсы"
        ordering = ['order']

    def __str__(self):
        return f"Тест для {self.task.title}"


class TaskSolution(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    task = models.ForeignKey(Task, on_delete=models.CASCADE, verbose_name="Задача")
    code = models.TextField(verbose_name="Код решения")
    is_correct = models.BooleanField(default=False, verbose_name="Правильное решение")
    execution_time = models.FloatField(null=True, blank=True, verbose_name="Время выполнения (мс)")
    memory_used = models.IntegerField(null=True, blank=True, verbose_name="Использовано памяти (КБ)")
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name="Время отправки")
    attempts = models.IntegerField(default=1, verbose_name="Количество попыток")

    class Meta:
        verbose_name = "Решение задачи"
        verbose_name_plural = "Решения задач"
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.user.username} - {self.task.title}"


class UserProgressTasks(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    task = models.ForeignKey(Task, on_delete=models.CASCADE, verbose_name="Задача")
    is_solved = models.BooleanField(default=False, verbose_name="Решена")
    best_solution = models.ForeignKey(TaskSolution, on_delete=models.SET_NULL, null=True, blank=True,
                                      verbose_name="Лучшее решение")
    attempts_count = models.IntegerField(default=0, verbose_name="Количество попыток")
    solved_at = models.DateTimeField(null=True, blank=True, verbose_name="Время решения")

    class Meta:
        verbose_name = "Прогресс пользователя"
        verbose_name_plural = "Прогресс пользователей"
        unique_together = ['user', 'task']

    def __str__(self):
        return f"{self.user.username} - {self.task.title}"