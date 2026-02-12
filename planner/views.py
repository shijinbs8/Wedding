from django.shortcuts import render
from .models import *
# Create your views here.
from django.contrib.auth.decorators import login_required

@login_required
def dashboard(request):
    ...



from django.shortcuts import render
from django.db.models import Sum
from .models import Category

from django.db.models import Sum
from .models import Category, Guest



from django.contrib.auth.views import LoginView

class CustomLoginView(LoginView):
    template_name = 'login.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Store custom session data
        self.request.session['username'] = self.request.user.username
        self.request.session['is_superuser'] = self.request.user.is_superuser

        return response

@login_required
def dashboard(request):
    username = request.session.get('username')

    categories = Category.objects.all()

    total_allocated = 0
    total_spent = 0

    for category in categories:
        if category.allocated_amount:
            total_allocated += category.allocated_amount

        total_spent += category.total_spent()

    total_remaining = total_allocated - total_spent

    # ---------------- GUEST COUNTS ----------------

    guests = Guest.objects.all()

    total_families = guests.count()

    total_people = guests.aggregate(
        Sum('family_count')
    )['family_count__sum'] or 0

    invited_people = guests.filter(invited=True).aggregate(
        Sum('family_count')
    )['family_count__sum'] or 0

    pending_people = total_people - invited_people

    # ---------------- CONTEXT ----------------

    context = {
        "categories": categories,
        "total_allocated": total_allocated,
        "total_spent": total_spent,
        "total_remaining": total_remaining,

        # Guest data
        "total_families": total_families,
        "total_people": total_people,
        "invited_people": invited_people,
        "pending_people": pending_people,
    }

    return render(request, "dashboard.html", context)



from django.shortcuts import render, redirect
from .models import Category, Expense

from django.shortcuts import render, redirect
from .models import Category, Expense

@login_required
def add_expense(request):

    categories = Category.objects.all()
    success = None
    error = None

    if request.method == "POST":
        category_id = request.POST.get("category")
        amount = request.POST.get("amount")
        description = request.POST.get("description")
        bill_image = request.FILES.get("bill_image")

        if not category_id or not amount:
            error = "Category and Amount are required."
        else:
            try:
                category = Category.objects.get(id=category_id)

                # Optional: Budget validation
                if category.remaining_amount() < float(amount):
                    error = "Budget exceeded for this category!"
                else:
                    Expense.objects.create(
                        category=category,
                        amount=amount,
                        description=description,
                        bill_image=bill_image
                    )
                    success = "Expense added successfully!"

            except Category.DoesNotExist:
                error = "Invalid category selected."

    return render(request, "add_expense.html", {
        "categories": categories,
        "success": success,
        "error": error,
    })


@login_required
def expense_list(request):

    # Expense entries
    expenses = Expense.objects.select_related("category").all()

    # Vendor payment entries
    vendor_payments = VendorPayment.objects.select_related(
        "vendor", "vendor__category"
    ).all()

    # Convert both into one combined list
    combined_list = []

    # Add Expenses
    for expense in expenses:
        combined_list.append({
            "type": "Expense",
            "category": expense.category.name,
            "amount": expense.amount,
            "date": expense.date,
            "description": expense.description,
        })

    # Add Vendor Payments
    for payment in vendor_payments:
        combined_list.append({
            "type": "Vendor Payment",
            "category": payment.vendor.category.name,
            "amount": payment.amount,
            "date": payment.payment_date,
            "description": f"{payment.vendor.name} ({payment.payment_mode})",
        })

    # Sort by date (latest first)
    combined_list = sorted(
        combined_list,
        key=lambda x: x["date"],
        reverse=True
    )

    return render(request, "expense_list.html", {
        "expenses": combined_list
    })

from django.shortcuts import render, get_object_or_404
@login_required
def category_detail(request, pk):

    category = get_object_or_404(Category, id=pk)
    expenses = category.expenses.all().order_by("-date")

    context = {
        "category": category,
        "expenses": expenses,
        "total_spent": category.total_spent(),
        "remaining": category.remaining_amount(),
    }

    return render(request, "category_detail.html", context)



from .models import Vendor, Category

@login_required
def add_vendor(request):

    categories = Category.objects.all()
    success = None

    if request.method == "POST":
        name = request.POST.get("name")
        category_id = request.POST.get("category")
        total_amount = request.POST.get("total_amount")

        if name and category_id and total_amount:
            category = Category.objects.get(id=category_id)

            Vendor.objects.create(
                name=name,
                category=category,
                total_amount=total_amount
            )

            success = "Vendor added successfully!"

    return render(request, "add_vendor.html", {
        "categories": categories,
        "success": success
    })

@login_required
def vendor_list(request):
    vendors = Vendor.objects.select_related("category").all()

    return render(request, "vendor_list.html", {
        "vendors": vendors
    })



from django.shortcuts import get_object_or_404
@login_required
def vendor_detail(request, pk):

    vendor = get_object_or_404(Vendor, id=pk)
    payments = vendor.payments.all().order_by("-payment_date")

    return render(request, "vendor_detail.html", {
        "vendor": vendor,
        "payments": payments,
        "total_paid": vendor.total_paid(),
        "balance": vendor.balance_amount(),
    })


@login_required
def add_payment(request, pk):

    vendor = get_object_or_404(Vendor, id=pk)

    if request.method == "POST":
        amount = request.POST.get("amount")
        note = request.POST.get("note")
        payment_mode = request.POST.get("payment_mode")

        vendor.payments.create(
            amount=amount,
            note=note,
            payment_mode=payment_mode
        )

        return redirect("vendor_detail", pk=vendor.id)

    return render(request, "add_payment.html", {"vendor": vendor})





def toggle_invite(request, pk):
    guest = get_object_or_404(Guest, pk=pk)
    guest.invited = not guest.invited
    guest.save()
    return redirect("guest_page")


from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from .models import Guest


def guest_page(request):

    # ADDING GUEST
    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        side = request.POST.get("side")
        family_count = request.POST.get("family_count")

        if name and side:
            Guest.objects.create(
                name=name,
                phone=phone,
                side=side,
                family_count=family_count if family_count else 1
            )
            return redirect("guest_page")

    # LIST (Last Added First)
    guests = Guest.objects.all().order_by("-id")

    # COUNTS
    total_families = guests.count()

    total_people = guests.aggregate(
        Sum('family_count')
    )['family_count__sum'] or 0

    invited_people = guests.filter(invited=True).aggregate(
        Sum('family_count')
    )['family_count__sum'] or 0

    pending_people = total_people - invited_people

    context = {
        "guests": guests,
        "total_families": total_families,
        "total_people": total_people,
        "invited_people": invited_people,
        "pending_people": pending_people,
    }

    return render(request, "add_guest.html", context)
