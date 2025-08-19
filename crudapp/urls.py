from django.contrib import admin
from django.urls import path
from .views import (
    EmployeeListView,
    Hi,
    EmployeeCreateView,
    EmployeeUpdateView,
    OrganizationCreateView,
    EmployeeDetailView,
    EmployeeDeleteView,
    OrganizationUpdateView,
    OrganizationListView,
    OrganizationDetailView,
    OrganizationDeleteView,
    Signup,
    Login,
    Logout,
)

app_name = "crudapp"

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),

    # Home
    path("", Hi.as_view(), name="home"),

    # Authentication
    path("signup/", Signup, name="signup"),
    path("login/", Login, name="login"),
    path("logout/", Logout, name="logout"),

    # Employee URLs
    path("employees/", EmployeeListView.as_view(), name="employee_list"),
    path("employees/create/", EmployeeCreateView.as_view(), name="create_employee"),
    path("employees/<int:pk>/", EmployeeDetailView.as_view(), name="employee_detail"),
    path("employees/<int:pk>/update/", EmployeeUpdateView.as_view(), name="employee_update"),
    path("employees/<int:pk>/delete/", EmployeeDeleteView.as_view(), name="employee_delete"),

    # Organization URLs
    path("organizations/", OrganizationListView.as_view(), name="organization_list"),
    path("organizations/create/", OrganizationCreateView.as_view(), name="create_organization"),
    path("organizations/<int:pk>/", OrganizationDetailView.as_view(), name="organization_detail"),
    path("organizations/<int:pk>/update/", OrganizationUpdateView.as_view(), name="update_organization"),
    path("organizations/<int:pk>/delete/", OrganizationDeleteView.as_view(), name="delete_organization"),
]
