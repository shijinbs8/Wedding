from django.db import models
from django.db.models import Sum



class Wedding(models.Model):
    bride_name = models.CharField(max_length=200)
    groom_name = models.CharField(max_length=200)
    wedding_date = models.DateField(null=True)
    total_budget = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.bride_name} & {self.groom_name}"

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    allocated_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True
    )

    def total_spent(self):

        # 1️⃣ Expense total
        expense_total = self.expenses.aggregate(
            Sum('amount')
        )['amount__sum'] or 0

        # 2️⃣ Vendor payments total (ADVANCE PAYMENTS)
        vendor_payment_total = VendorPayment.objects.filter(
            vendor__category=self
        ).aggregate(
            Sum('amount')
        )['amount__sum'] or 0

        # 3️⃣ Total spent
        return expense_total + vendor_payment_total


    def remaining_amount(self):
        allocated = self.allocated_amount or 0
        return allocated - self.total_spent()

    def __str__(self):
        return self.name





class Vendor(models.Model):
  
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)

    def total_paid(self):
        return self.payments.aggregate(Sum('amount'))['amount__sum'] or 0

    def balance_amount(self):
        return self.total_amount - self.total_paid()

    def __str__(self):
        return self.name


class VendorPayment(models.Model):
    vendor = models.ForeignKey(
        Vendor,
        related_name="payments",
        on_delete=models.CASCADE
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateField(auto_now_add=True)
    note = models.TextField(blank=True)
    payment_mode = models.CharField(
    max_length=20,
    choices=[
        ('cash','Cash'),
        ('upi','UPI'),
        ('bank','Bank Transfer')
    ],
    default='cash'
)

    def __str__(self):
        return f"{self.vendor.name} - ₹{self.amount}"


class Expense(models.Model):
    category = models.ForeignKey(Category, related_name="expenses", on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField(blank=True)
    date = models.DateField(auto_now_add=True)
    bill_image = models.ImageField(upload_to='expense_bills/', null=True, blank=True)

    def __str__(self):
        return f"{self.category.name} - ₹{self.amount}"



class Guest(models.Model):
 
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, blank=True)

    side = models.CharField(
        max_length=20,
        choices=[
            ('bride', 'Bride Side'),
            ('groom', 'Groom Side')
        ]
    )

    family_count = models.PositiveIntegerField(default=1)  # 👈 ADD THIS

    invited = models.BooleanField(default=False)
    attended = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.family_count})"

