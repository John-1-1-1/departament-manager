from typing import Any, Dict
import pytest
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework.response import Response
from company.models import Department, Employee
from tests import BaseTest

@pytest.mark.django_db
class TestDepartmentAPI(BaseTest):

    def test_create_department_success(self, client: APIClient) -> None:
        """Проверка: создание объекта Департамент"""
        url: str = "/api/departments/"
        data: Dict[str, str] = {"name": "Тест"}
        response: Response = client.post(url, data)

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["name"] == "Тест"
        assert Department.objects.filter(name="Тест").exists()

    def test_name_trimming(self, client: APIClient) -> None:
        """Проверка: автоматическая очистка пробелов в названии"""
        url: str = "/api/departments/"
        data: Dict[str, str] = {"name": " Тест "}
        response: Response = client.post(url, data)

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["name"] == "Тест"
        assert Department.objects.filter(name="Тест").exists()

    def test_create_cycle_forbidden(self, client: APIClient) -> None:
        """Проверка: нельзя переместить родителя в собственного ребенка"""
        dep1: Department = Department.objects.create(name="Parent")
        dep2: Department = Department.objects.create(name="Child", parent=dep1)

        url: str = f"/api/departments/{dep1.id}/"
        data: Dict[str, Any] = {"parent": dep2.id}

        response: Response = client.patch(url, data, content_type='application/json')

        assert response.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_409_CONFLICT]
        assert "Цикл" in str(response.data)

    def test_get_department_with_depth_1(self, client: APIClient, setup_hierarchy: Any) -> None:
        """Проверка depth=1: видны только прямые потомки"""
        url: str = f"/api/departments/{self.root.id}/?depth=1"
        response: Response = client.get(url)

        assert response.status_code == status.HTTP_200_OK
        data: Dict[str, Any] = response.data
        assert data["name"] == "Root"
        assert len(data["children"]) == 1
        assert data["children"][0]["name"] == "Child"
        assert data["children"][0]["children"] == []

    def test_get_department_with_depth_2(self, client: APIClient, setup_hierarchy: Any) -> None:
        """Проверка depth=2: видны и дети, и внуки"""
        url: str = f"/api/departments/{self.root.id}/?depth=2"
        response: Response = client.get(url)

        assert response.status_code == status.HTTP_200_OK
        child_data: Dict[str, Any] = response.data["children"][0]
        assert child_data["children"][0]["name"] == "Grandchild"

    def test_move_to_root_success(self, client: APIClient) -> None:
        """Проверка перемещения департамента в корень (сделать его главным)"""
        parent: Department = Department.objects.create(name="Parent")
        child: Department = Department.objects.create(name="Child", parent=parent)

        url: str = f"/api/departments/{child.id}/"
        data: Dict[str, Any] = {"parent": None}

        response: Response = client.patch(url, data, content_type='application/json')

        assert response.status_code == status.HTTP_200_OK
        child.refresh_from_db()
        assert child.parent is None

    def test_delete_department_cascade(self, client: APIClient) -> None:
        """
        Проверка: удаление в режиме cascade.
        Сотрудники должны удалиться вместе с подразделением.
        """
        dept: Department = Department.objects.create(name="Отдел на удаление")
        emp1: Employee = Employee.objects.create(full_name="Ivanov", position="Dev", department=dept)
        emp2: Employee = Employee.objects.create(full_name="Petrov", position="Dev", department=dept)

        url: str = f"/api/departments/{dept.id}/"
        response: Response = client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Department.objects.filter(id=dept.id).exists()
        assert not Employee.objects.filter(id=emp1.id).exists()
        assert not Employee.objects.filter(id=emp2.id).exists()