from rest_framework import serializers
from .models import Product, ShoppingCart, Order, Payment, Review, UserProfile
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        validate_password(password, user)  # Validate password
        user.set_password(password)
        user.save()
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'address', 'phone']


class ProductSerializer(serializers.ModelSerializer):
    vendor = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'images', 'price', 'stockLevel', 'vendor', 'category', 'averageRating']


class CartItemSerializer(serializers.Serializer):
    productId = serializers.UUIDField()
    quantity = serializers.IntegerField()
    priceAtTimeOfAdding = serializers.DecimalField(max_digits=10, decimal_places=2)


class ShoppingCartSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    items = CartItemSerializer(many=True, required=False)
    class Meta:
        model = ShoppingCart
        fields = ['id', 'user', 'items', 'totalAmount', 'discountCode']
        read_only_fields = ['totalAmount']


class OrderSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    payment = serializers.PrimaryKeyRelatedField(queryset=Payment.objects.all(), required=False, allow_null=True)
    items = CartItemSerializer(many=True, required=False)
    class Meta:
        model = Order
        fields = ['id', 'user', 'orderDate', 'status', 'totalAmount', 'billingAddress', 'shippingAddress', 'payment', 'trackingNumber', 'items']
        read_only_fields = ['orderDate']


class PaymentSerializer(serializers.ModelSerializer):
    order = serializers.PrimaryKeyRelatedField(queryset=Order.objects.all())

    class Meta:
        model = Payment
        fields = ['id', 'order', 'gatewayTransactionId', 'amount', 'status', 'paymentMethod', 'timestamp']
        read_only_fields = ['timestamp']


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())

    class Meta:
        model = Review
        fields = ['id', 'product', 'user', 'rating', 'comment', 'reviewDate', 'status']
        read_only_fields = ['reviewDate']