import pytest
from company.models import Department, Employee


class BaseTest:
    @pytest.fixture
    def setup_hierarchy(self):
        """Создаем дерево: Root -> Child -> Grandchild"""
        self.root = Department.objects.create(name="Root")
        self.child = Department.objects.create(name="Child", parent=self.root)
        self.grandchild = Department.objects.create(name="Grandchild", parent=self.child)

        self.emp_root = Employee.objects.create(
            full_name="Root Emp", position="Manager", department=self.root
        )
        self.emp_child = Employee.objects.create(
            full_name="Child Emp", position="Dev", department=self.child
        )