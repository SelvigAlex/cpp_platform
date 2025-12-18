from django.db import models
from django.contrib.auth.models import User

class Module(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    order_number = models.IntegerField(default=1)
    
    class Meta:
        ordering = ['order_number']
    
    def __str__(self):
        return self.title

class TheoryMaterial(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    content = models.TextField()
    order_number = models.IntegerField(default=1)
    
    class Meta:
        ordering = ['module', 'order_number']
    
    def __str__(self):
        return f"{self.module.title} - {self.title}"
    
    def get_next_material(self):
        """Возвращает следующий материал в модуле"""
        next_materials = TheoryMaterial.objects.filter(
            module=self.module,
            order_number__gt=self.order_number
        ).order_by('order_number')
        
        return next_materials.first() if next_materials else None

class UserProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    theory_read = models.BooleanField(default=False)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'module']
        verbose_name_plural = 'User progress'
    
    def __str__(self):
        return f"{self.user.username} - {self.module.title}"