import json
from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.db.models.functions import TruncWeek, TruncMonth
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404

from .models import Income, Expense, Category
from .forms import IncomeForm, ExpenseForm, CategoryForm
from .utils import sum_amount, range_daily, range_weekly, range_monthly, spending_warning
from .reports import generate_report_pdf

def _build_category_tree(categories, parent=None):
    nodes = []
    for cat in [c for c in categories if c.parent_id == parent]:
        nodes.append({
            "item": cat,
            "children": _build_category_tree(categories, cat.id)
        })
    return nodes

@login_required
def dashboard(request):
    user = request.user
    incomes = Income.objects.filter(user=user)
    expenses = Expense.objects.filter(user=user)

    total_income = sum_amount(incomes)
    total_expense = sum_amount(expenses)
    balance = total_income - total_expense

    spend_pct = (total_expense / total_income * 100.0) if total_income > 0 else 0.0
    warning = spending_warning(total_income, total_expense)

    cat_rows = (
        expenses.values("category__name", "custom_category")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )
    pie_labels = []
    pie_values = []
    for r in cat_rows:
        label = r["category__name"] or (r["custom_category"] or "Uncategorized")
        pie_labels.append(label)
        pie_values.append(float(r["total"] or 0))

    bar_rows = (
        expenses.annotate(w=TruncWeek("date"))
        .values("w")
        .annotate(total=Sum("amount"))
        .order_by("w")
    )
    bar_labels = [r["w"].strftime("%Y-%m-%d") for r in bar_rows]
    bar_values = [float(r["total"] or 0) for r in bar_rows]

    line_rows = (
        expenses.annotate(m=TruncMonth("date"))
        .values("m")
        .annotate(total=Sum("amount"))
        .order_by("m")
    )
    line_labels = [r["m"].strftime("%Y-%m") for r in line_rows]
    line_values = [float(r["total"] or 0) for r in line_rows]

    today = date.today()
    d1, d2 = range_daily(today)
    w1, w2 = range_weekly(today)
    m1, m2 = range_monthly(today)
    daily_exp = sum_amount(expenses.filter(date__range=[d1, d2]))
    weekly_exp = sum_amount(expenses.filter(date__range=[w1, w2]))
    monthly_exp = sum_amount(expenses.filter(date__range=[m1, m2]))

    ctx = {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance,
        "spend_pct": round(spend_pct, 2),
        "warning": warning,
        "daily_exp": daily_exp,
        "weekly_exp": weekly_exp,
        "monthly_exp": monthly_exp,
        "pie_labels": json.dumps(pie_labels),
        "pie_values": json.dumps(pie_values),
        "bar_labels": json.dumps(bar_labels),
        "bar_values": json.dumps(bar_values),
        "line_labels": json.dumps(line_labels),
        "line_values": json.dumps(line_values),
    }
    return render(request, "finance/dashboard.html", ctx)

@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user)
    return render(request, "finance/income_list.html", {"incomes": incomes})

@login_required
def income_add(request):
    form = IncomeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.user = request.user
        obj.save()
        messages.success(request, "Income added.")
        total_income = sum_amount(Income.objects.filter(user=request.user))
        total_expense = sum_amount(Expense.objects.filter(user=request.user))
        warn = spending_warning(total_income, total_expense)
        if warn:
            messages.warning(request, warn)

        return redirect("income_list")
    suggestions = list(Income.objects.filter(user=request.user).exclude(source="").values_list("source", flat=True).distinct().order_by("source"))
    return render(request, "finance/income_form.html", {"form": form, "title": "Add Income", "income_source_suggestions": suggestions})

@login_required
def income_edit(request, pk):
    obj = get_object_or_404(Income, pk=pk, user=request.user)
    form = IncomeForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Income updated.")
        total_income = sum_amount(Income.objects.filter(user=request.user))
        total_expense = sum_amount(Expense.objects.filter(user=request.user))
        warn = spending_warning(total_income, total_expense)
        if warn:
            messages.warning(request, warn)

        return redirect("income_list")
    suggestions = list(Income.objects.filter(user=request.user).exclude(source="").values_list("source", flat=True).distinct().order_by("source"))
    return render(request, "finance/income_form.html", {"form": form, "title": "Edit Income", "income_source_suggestions": suggestions})

@login_required
def income_delete(request, pk):
    obj = get_object_or_404(Income, pk=pk, user=request.user)
    if request.method == "POST":
        obj.delete()
        messages.info(request, "Income deleted.")
        return redirect("income_list")
    return render(request, "finance/confirm_delete.html", {"title": "Delete Income", "object": obj})

@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user)
    return render(request, "finance/expense_list.html", {"expenses": expenses})

@login_required
def expense_add(request):
    form = ExpenseForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.user = request.user
        obj.save()
        messages.success(request, "Expense added.")
        total_income = sum_amount(Income.objects.filter(user=request.user))
        total_expense = sum_amount(Expense.objects.filter(user=request.user))
        warn = spending_warning(total_income, total_expense)
        if warn:
            messages.warning(request, warn)

        return redirect("expense_list")
    return render(request, "finance/expense_form.html", {"form": form, "title": "Add Expense"})

@login_required
def expense_edit(request, pk):
    obj = get_object_or_404(Expense, pk=pk, user=request.user)
    form = ExpenseForm(request.POST or None, instance=obj, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Expense updated.")
        total_income = sum_amount(Income.objects.filter(user=request.user))
        total_expense = sum_amount(Expense.objects.filter(user=request.user))
        warn = spending_warning(total_income, total_expense)
        if warn:
            messages.warning(request, warn)

        return redirect("expense_list")
    return render(request, "finance/expense_form.html", {"form": form, "title": "Edit Expense"})

@login_required
def expense_delete(request, pk):
    obj = get_object_or_404(Expense, pk=pk, user=request.user)
    if request.method == "POST":
        obj.delete()
        messages.info(request, "Expense deleted.")
        return redirect("expense_list")
    return render(request, "finance/confirm_delete.html", {"title": "Delete Expense", "object": obj})

@login_required
def category_list(request):
    categories = list(Category.objects.filter(user=request.user).select_related("parent").order_by("category_type", "name"))
    form = CategoryForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.user = request.user
        obj.save()
        messages.success(request, "Category added.")
        return redirect("category_list")

    income_tree = _build_category_tree([c for c in categories if c.category_type == "income"])
    expense_tree = _build_category_tree([c for c in categories if c.category_type == "expense"])
    return render(request, "finance/category_list.html", {
        "income_tree": income_tree,
        "expense_tree": expense_tree,
        "form": form,
        "page_title": "Add Category / Subcategory",
        "submit_label": "Save Category",
        "editing": False,
    })

@login_required
def category_edit(request, pk):
    obj = get_object_or_404(Category, pk=pk, user=request.user)
    form = CategoryForm(request.POST or None, instance=obj, user=request.user)
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        updated.user = request.user
        updated.save()
        messages.success(request, "Category updated.")
        return redirect("category_list")

    categories = list(Category.objects.filter(user=request.user).select_related("parent").order_by("category_type", "name"))
    income_tree = _build_category_tree([c for c in categories if c.category_type == "income"])
    expense_tree = _build_category_tree([c for c in categories if c.category_type == "expense"])
    return render(request, "finance/category_list.html", {
        "income_tree": income_tree,
        "expense_tree": expense_tree,
        "form": form,
        "page_title": "Edit Category / Subcategory",
        "submit_label": "Update Category",
        "editing": True,
        "editing_category": obj,
    })

@login_required
def reports_page(request):
    return render(request, "finance/reports.html")

@login_required
def download_report(request, period):
    today = date.today()
    if period == "daily":
        start, end = range_daily(today)
        title = "Daily Expense Report"
    elif period == "weekly":
        start, end = range_weekly(today)
        title = "Weekly Expense Report"
    elif period == "monthly":
        start, end = range_monthly(today)
        title = "Monthly Expense Report"
    else:
        messages.error(request, "Invalid report period.")
        return redirect("reports")

    pdf_bytes = generate_report_pdf(request.user, title, start, end)
    resp = HttpResponse(pdf_bytes, content_type="application/pdf")
    resp["Content-Disposition"] = f'attachment; filename="{period}_report.pdf"'
    return resp
