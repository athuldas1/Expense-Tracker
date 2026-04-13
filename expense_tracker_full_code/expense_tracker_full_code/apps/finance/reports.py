from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from django.db.models import Sum
from .models import Income, Expense

def generate_report_pdf(user, title, start_date, end_date):
    incomes = Income.objects.filter(user=user, date__range=[start_date, end_date]).order_by("date")
    expenses = Expense.objects.filter(user=user, date__range=[start_date, end_date]).order_by("date")

    total_income = float(incomes.aggregate(s=Sum("amount"))["s"] or 0)
    total_expense = float(expenses.aggregate(s=Sum("amount"))["s"] or 0)
    balance = total_income - total_expense

    cat_rows = (
        expenses.values("category__name", "custom_category")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    buff = BytesIO()
    c = canvas.Canvas(buff, pagesize=A4)
    W, H = A4
    y = H - 50

    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, y, title)
    y -= 22

    c.setFont("Helvetica", 11)
    c.drawString(40, y, f"User: {user.name} ({user.email})")
    y -= 16
    c.drawString(40, y, f"Date Range: {start_date} to {end_date}")
    y -= 22

    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, "Summary")
    y -= 16
    c.setFont("Helvetica", 11)
    c.drawString(40, y, f"Total Income: {total_income:.2f}")
    y -= 14
    c.drawString(40, y, f"Total Expenses: {total_expense:.2f}")
    y -= 14
    c.drawString(40, y, f"Remaining Balance: {balance:.2f}")
    y -= 20

    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, "Category Breakdown")
    y -= 16
    c.setFont("Helvetica", 11)

    for r in cat_rows:
        label = r["category__name"] or (r["custom_category"] or "Uncategorized")
        amt = float(r["total"] or 0)
        c.drawString(50, y, f"- {label}: {amt:.2f}")
        y -= 14
        if y < 80:
            c.showPage()
            y = H - 50
            c.setFont("Helvetica", 11)

    c.showPage()
    c.save()
    buff.seek(0)
    return buff.getvalue()
