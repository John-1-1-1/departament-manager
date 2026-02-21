from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db import transaction
from .models import Department, Employee
from .serializers import DepartmentDetailSerializer, EmployeeSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentDetailSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        # Извлекаем параметры из Query Params
        context['depth'] = int(self.request.query_params.get('depth', 1))
        context['include_employees'] = self.request.query_params.get('include_employees', 'true').lower() == 'true'
        return context

    @action(detail=True, methods=['post'], url_path='employees')
    def add_employee(self, request, pk=None):
        department = self.get_object()
        serializer = EmployeeSerializer(data={**request.data, 'department': department.id})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        mode = request.query_params.get('mode', 'cascade')

        if mode == 'reassign':
            target_id = request.query_params.get('reassign_to_department_id')
            if not target_id:
                return Response({"error": "reassign_to_department_id required"}, status=400)

            with transaction.atomic():
                Employee.objects.filter(department=instance).update(department_id=target_id)
                instance.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        return super().destroy(request, *args, **kwargs)