from django.db import models
from decimal import Decimal
from django.contrib.auth.models import User

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('food', 'អាហារ និងភេសជ្ជៈ'),
        ('electronics', 'អេឡិចត្រូនិក'),
        ('clothing', 'សម្លៀកបំពាក់'),
        ('household', 'គ្រឿងសង្ហារឹម'),
        ('other', 'ផ្សេងៗ'),
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    barcode = models.CharField(max_length=50, unique=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} — ${self.price} (ស្តុក: {self.stock})"

    class Meta:
        ordering = ['name']


class Order(models.Model):
    STATUS_CHOICES = [
        ('open', 'បានបើក'),
        ('paid', 'បានបង់'),
        ('refunded', 'បានសង'),
        ('cancelled', 'បានលុបចោល'),
    ]

    cashier    = models.ForeignKey(User,on_delete=models.SET_NULL,   null=True,related_name='orders',)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    @property
    def total(self):
        subtotal = sum(
            (item.subtotal for item in self.items.all()),
            Decimal("0.00")
        )

        try:
            return subtotal - self.discount.amount
        except Discount.DoesNotExist:
            return subtotal

    def __str__(self):
        return f"ការបញ្ជាទិញ #{self.pk} [{self.status.upper()}] — ${self.total:.2f}"

    class Meta:
        ordering = ['-created_at']


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField(default=1)

    unit_price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.quantity} × {self.product.name} @ ${self.unit_price}"


class Discount(models.Model):
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='discount'
    )

    description = models.CharField(max_length=200)

    amount = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.description} (-${self.amount}) Order #{self.order.pk}"
from django.db import models
from decimal import Decimal


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('food', 'អាហារ និងភេសជ្ជៈ'),
        ('electronics', 'អេឡិចត្រូនិក'),
        ('clothing', 'សម្លៀកបំពាក់'),
        ('household', 'គ្រឿងសង្ហារឹម'),
        ('other', 'ផ្សេងៗ'),
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    barcode = models.CharField(max_length=50, unique=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} — ${self.price}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('open', 'បានបើក'),
        ('paid', 'បានបង់'),
        ('refunded', 'បានសង'),
        ('cancelled', 'បានលុបចោល'),
    ]

    cashier = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    @property
    def total(self):
        subtotal = sum(
            (item.subtotal for item in self.items.all()),
            Decimal("0.00")
        )

        try:
            return subtotal - self.discount.amount
        except:
            return subtotal

    def __str__(self):
        return f"Order #{self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def subtotal(self):
        return self.unit_price * self.quantity


class Discount(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='discount')
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.description}"