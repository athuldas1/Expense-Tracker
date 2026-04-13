from django import forms
from .models import Income, Expense, Category

class IncomeForm(forms.ModelForm):
    class Meta:
        model = Income
        fields = ["amount", "source", "date", "note"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "source": forms.TextInput(attrs={"list": "income-source-suggestions", "autocomplete": "off"}),
        }

class ExpenseForm(forms.ModelForm):
    category = forms.ModelChoiceField(queryset=Category.objects.none(), required=False)
    custom_category = forms.CharField(max_length=60, required=False, widget=forms.TextInput(attrs={"list": "category-suggestions", "autocomplete": "off"}))

    class Meta:
        model = Expense
        fields = ["amount", "date", "description", "category", "custom_category"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user")
        super().__init__(*args, **kwargs)
        qs = Category.objects.filter(user=user, category_type="expense").select_related("parent").order_by("name")
        self.fields["category"].queryset = qs
        self.fields["category"].label_from_instance = lambda obj: obj.full_label()

    def clean(self):
        cleaned = super().clean()
        cat = cleaned.get("category")
        custom = (cleaned.get("custom_category") or "").strip()
        if not cat and not custom:
            raise forms.ValidationError("Select a category OR enter a custom category.")
        return cleaned

class CategoryForm(forms.ModelForm):
    parent = forms.ModelChoiceField(queryset=Category.objects.none(), required=False)

    class Meta:
        model = Category
        fields = ["category_type", "name", "parent"]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user")
        super().__init__(*args, **kwargs)
        self.user = user
        qs = Category.objects.filter(user=user).select_related("parent").order_by("category_type", "name")
        self.fields["parent"].queryset = qs
        self.fields["parent"].label_from_instance = lambda obj: f"{obj.get_category_type_display()} - {obj.full_label()}"

    def clean(self):
        cleaned = super().clean()
        parent = cleaned.get("parent")
        category_type = cleaned.get("category_type")
        if parent and parent.category_type != category_type:
            raise forms.ValidationError("Parent category type must match the selected category type.")
        return cleaned
