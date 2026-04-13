from django.urls import path
from .views import (
    dashboard,
    income_list, income_add, income_edit, income_delete,
    expense_list, expense_add, expense_edit, expense_delete,
    category_list, category_edit,
    reports_page, download_report,
)

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("income/", income_list, name="income_list"),
    path("income/add/", income_add, name="income_add"),
    path("income/<int:pk>/edit/", income_edit, name="income_edit"),
    path("income/<int:pk>/delete/", income_delete, name="income_delete"),

    path("expenses/", expense_list, name="expense_list"),
    path("expenses/add/", expense_add, name="expense_add"),
    path("expenses/<int:pk>/edit/", expense_edit, name="expense_edit"),
    path("expenses/<int:pk>/delete/", expense_delete, name="expense_delete"),

    path("categories/", category_list, name="category_list"),
    path("categories/<int:pk>/edit/", category_edit, name="category_edit"),

    path("reports/", reports_page, name="reports"),
    path("reports/<str:period>/download/", download_report, name="download_report"),
]
