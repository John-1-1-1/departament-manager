from typing import Any, Optional
from django.db import models
from django.core.validators import MinLengthValidator

class Department(models.Model):
    name: str = models.CharField(max_length=200, validators=[MinLengthValidator(1)])
    parent: Optional['Department'] = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('name', 'parent')

    def __str__(self) -> str:
        return str(self.name)

    def save(self, *args: Any, **kwargs: Any) -> None:
        if self.name:
            self.name = self.name.strip()
        super().save(*args, **kwargs)

class Employee(models.Model):
    department: Department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='employees'
    )
    full_name: str = models.CharField(max_length=200, validators=[MinLengthValidator(1)])
    position: str = models.CharField(max_length=200, validators=[MinLengthValidator(1)])
    hired_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.full_name} ({self.position})"