from typing import List, Dict, Any, Optional
from rest_framework import serializers
from .models import Department, Employee


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = '__all__'


class DepartmentDetailSerializer(serializers.ModelSerializer):
    employees = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'parent', 'created_at', 'employees', 'children']

    def get_employees(self, obj: Department) -> List[Dict[str, Any]]:
        """Типизация: возвращает список словарей с данными сотрудников."""
        if not self.context.get('include_employees', True):
            return []

        employees = obj.employees.all().order_by('created_at')
        return EmployeeSerializer(employees, many=True).data

    def get_children(self, obj: Department) -> List[Dict[str, Any]]:
        """Типизация: рекурсивно возвращает список вложенных подразделений."""
        depth: int = self.context.get('depth', 1)
        if depth <= 0:
            return []

        serializer = DepartmentDetailSerializer(
            obj.children.all(),
            many=True,
            context={
                'depth': depth - 1,
                'include_employees': self.context.get('include_employees')
            }
        )
        return serializer.data

    def validate(self, attrs: Dict[str, Any]) -> Dict[str, Any]:
        """Типизация: проверка на циклическую зависимость."""
        parent: Optional[Department] = attrs.get('parent')

        if self.instance and parent:
            curr: Optional[Department] = parent
            while curr is not None:
                if curr.id == self.instance.id:
                    raise serializers.ValidationError(
                        "Цикл в структуре: нельзя переместить подразделение внутрь своего потомка."
                    )
                curr = curr.parent
        return attrs