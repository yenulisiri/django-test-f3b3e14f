from django.db import models
from django.contrib.auth.models import User
import uuid
from django.core.validators import MinValueValidator, MaxValueValidator


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    address = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.user.username


class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    description = models.TextField()
    images = models.TextField()  # Store URLs as comma-separated values
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stockLevel = models.IntegerField(default=0)
    vendor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='products')
    category = models.CharField(max_length=255)
    averageRating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)

    def getDetails(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "images": self.images,
            "price": self.price,
            "stockLevel": self.stockLevel,
            "vendorId": self.vendor.id,
            "category": self.category,
            "averageRating": self.averageRating,
        }

    def updateStock(self, quantity):
        self.stockLevel += quantity
        self.save()

    def __str__(self):
        return self.name


class CartItem(models.Model):
    productId = models.UUIDField()
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    priceAtTimeOfAdding = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Product ID: {self.productId}, Quantity: {self.quantity}"


class ShoppingCart(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='shopping_cart')
    items = models.JSONField(default=list)  # Store CartItem data as a list of dictionaries
    totalAmount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    discountCode = models.CharField(max_length=50, blank=True, null=True)

    def addItem(self, product, quantity):
        item = {
            'productId': str(product.id),
            'quantity': quantity,
            'priceAtTimeOfAdding': str(product.price)
        }

        for existing_item in self.items:
            if existing_item['productId'] == item['productId']:
                existing_item['quantity'] += quantity
                self.save()
                return

        self.items.append(item)
        self.save()
        self.update_total_amount()

    def removeItem(self, product):
        product_id_str = str(product.id)  # Convert UUID to string for comparison
        self.items = [item for item in self.items if item['productId'] != product_id_str]
        self.save()
        self.update_total_amount()

    def updateItemQuantity(self, product, quantity):
        product_id_str = str(product.id)  # Convert UUID to string
        for item in self.items:
            if item['productId'] == product_id_str:
                item['quantity'] = quantity
                self.save()
                break
        self.update_total_amount()

    def clearCart(self):
        self.items = []
        self.totalAmount = 0.00
        self.discountCode = None
        self.save()

    def update_total_amount(self):
        total = 0
        for item in self.items:
            total += float(item['priceAtTimeOfAdding']) * item['quantity']
        self.totalAmount = total
        self.save()

    def __str__(self):
        return f"Cart for user: {self.user.username}"


class Order(models.Model):
    OrderStatus = models.TextChoices('OrderStatus', 'PENDING PROCESSING SHIPPED DELIVERED COMPLETED CANCELED REFUNDED')
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    orderDate = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    totalAmount = models.DecimalField(max_digits=10, decimal_places=2)
    billingAddress = models.CharField(max_length=255)
    shippingAddress = models.CharField(max_length=255)
    payment = models.ForeignKey('Payment', on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    trackingNumber = models.CharField(max_length=100, blank=True, null=True)
    items = models.JSONField(default=list)

    def updateStatus(self, newStatus):
        self.status = newStatus
        self.save()

    def getOrderDetails(self):
        return {
            "id": self.id,
            "userId": self.user.id,
            "orderDate": self.orderDate,
            "status": self.status,
            "totalAmount": self.totalAmount,
            "billingAddress": self.billingAddress,
            "shippingAddress": self.shippingAddress,
            "paymentId": self.payment.id if self.payment else None,
            "trackingNumber": self.trackingNumber,
        }

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


class Payment(models.Model):
    PaymentStatus = models.TextChoices('PaymentStatus', 'PENDING SUCCESS FAILED REFUNDED')
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    gatewayTransactionId = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    paymentMethod = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)

    def processPayment(self):
        pass

    def getStatus(self):
        return self.status

    def __str__(self):
        return f"Payment #{self.id} for Order #{self.order.id}"


class Review(models.Model):
    ReviewStatus = models.TextChoices('ReviewStatus', 'PENDING APPROVED REJECTED')
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    reviewDate = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, choices=ReviewStatus.choices, default=ReviewStatus.PENDING)

    def submit(self):
        self.save()
        self.update_product_rating()

    def moderate(self, status):
        self.status = status
        self.save()

    def update_product_rating(self):
        reviews = self.product.reviews.all()
        if reviews:
            total_rating = sum(review.rating for review in reviews)
            self.product.averageRating = total_rating / reviews.count()
        else:
            self.product.averageRating = 0
        self.product.save()

    def __str__(self):
        return f"Review by {self.user.username} for {self.product.name}"