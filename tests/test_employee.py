from typing import Any, Dict
import pytest
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework.response import Response
from company.models import Department, Employee
from tests import BaseTest

@pytest.mark.django_db
class TestEmployeeAPI(BaseTest):

    def test_create_employee_in_non_existent_department_fails(self, client: APIClient) -> None:
        """
        Проверка: нельзя создать сотрудника в несуществующем подразделении.
        Ожидаемый результат: 404 Not Found.
        """
        fake_id: int = 99999
        url: str = f"/api/departments/{fake_id}/employees/"

        payload: Dict[str, str] = {
            "full_name": "Призрачный Гость",
            "position": "Ghost Developer",
            "hired_at": "2026-01-01"
        }

        response: Response = client.post(url, data=payload, content_type='application/json')

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert Employee.objects.filter(full_name="Призрачный Гость").count() == 0

    def test_exclude_employees_flag(self, client: APIClient, setup_hierarchy: Any) -> None:
        """Проверка флага include_employees=false: сотрудники не должны попасть в выдачу."""
        url: str = f"/api/departments/{self.root.id}/?include_employees=false"
        response: Response = client.get(url)

        assert response.status_code == status.HTTP_200_OK
        data: Dict[str, Any] = response.data
        assert data["employees"] == []
        assert data["children"][0]["employees"] == []

    def test_create_employee_in_department(self, client: APIClient) -> None:
        """Проверка: успешное создание сотрудника в существующем отделе."""
        dept: Department = Department.objects.create(name="Разработка")
        url: str = f"/api/departments/{dept.id}/employees/"

        payload: Dict[str, str] = {
            "full_name": "Иванов Иван Иванович",
            "position": "Python Developer",
            "hired_at": "2023-01-15"
        }

        response: Response = client.post(url, data=payload, content_type='application/json')

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["full_name"] == payload["full_name"]
        assert response.data["position"] == payload["position"]

        employee_in_db: Employee = Employee.objects.get(id=response.data["id"])
        assert employee_in_db.department.id == dept.id
        assert employee_in_db.full_name == "Иванов Иван Иванович"