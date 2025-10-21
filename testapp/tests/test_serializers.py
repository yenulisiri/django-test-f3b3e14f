from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Product, ShoppingCart, Order, Payment, Review, UserProfile
from testapp.serializers import UserSerializer, ProductSerializer, ShoppingCartSerializer, OrderSerializer, \
    PaymentSerializer, ReviewSerializer, UserProfileSerializer
from decimal import Decimal
import uuid


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.product = Product.objects.create(
            name='Test Product',
            description='Test description',
            images='image1.jpg,image2.jpg',
            price=19.99,
            stockLevel=10,
            vendor=self.user,
            category='Test Category',
            averageRating=4.5
        )
        self.cart = ShoppingCart.objects.create(user=self.user)
        self.order = Order.objects.create(
            user=self.user,
            totalAmount=100.00,
            billingAddress='123 Billing St',
            shippingAddress='456 Shipping St'
        )
        self.payment = Payment.objects.create(
            order=self.order,
            gatewayTransactionId='12345',
            amount=100.00,
            paymentMethod='Credit Card'
        )
        self.review = Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            comment='Great product!'
        )

    def test_user_serializer_valid_data(self):
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'newpass123',
            'first_name': 'First',
            'last_name': 'Last'
        }
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.username, 'newuser')
        self.assertTrue(user.check_password('newpass123'))

    def test_user_serializer_invalid_data(self):
        data = {
            'username': 'invalid username',  #Invalid username - contains space
            'email': 'invalidemail',
            'password': 'weak',
            'first_name': 'First',
            'last_name': 'Last'
        }
        serializer = UserSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
        self.assertIn('username', serializer.errors)
        self.assertIn('password', serializer.errors)

    def test_user_profile_serializer_valid_data(self):
        profile = UserProfile.objects.create(user=self.user, address='123 Test St', phone='555-1234')
        serializer = UserProfileSerializer(profile)
        self.assertEqual(serializer.data['address'], '123 Test St')
        self.assertEqual(serializer.data['phone'], '555-1234')
        self.assertEqual(serializer.data['user']['username'], 'testuser')

    def test_product_serializer_valid_data(self):
        data = {
            'name': 'New Product',
            'description': 'New Description',
            'images': 'newimage.jpg',
            'price': 29.99,
            'stockLevel': 20,
            'vendor': self.user.id,
            'category': 'New Category',
            'averageRating': 0.00
        }
        serializer = ProductSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        product = serializer.save()
        self.assertEqual(product.name, 'New Product')

    def test_product_serializer_invalid_data(self):
        data = {
            'name': 'New Product',
            'description': 'New Description',
            'images': 'newimage.jpg',
            'price': -29.99,  # Invalid price
            'stockLevel': 20,
            'vendor': self.user.id,
            'category': 'New Category'
        }
        serializer = ProductSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('price', serializer.errors)

    def test_shopping_cart_serializer_valid_data(self):
        data = {'user': self.user.id, 'items': []}
        serializer = ShoppingCartSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        cart = serializer.save()
        self.assertEqual(cart.user, self.user)

    def test_shopping_cart_serializer_invalid_data(self):
        data = {'user': 'invalid'}  # Invalid user ID
        serializer = ShoppingCartSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('user', serializer.errors)

    def test_order_serializer_valid_data(self):
        data = {
            'user': self.user.id,
            'totalAmount': 150.00,
            'billingAddress': 'New Billing Address',
            'shippingAddress': 'New Shipping Address'
        }
        serializer = OrderSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        order = serializer.save()
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.billingAddress, 'New Billing Address')
        self.assertEqual(order.shippingAddress, 'New Shipping Address')

    def test_order_serializer_invalid_data(self):
        data = {
            'user': 'invalid',  # Invalid user ID
            'totalAmount': 150.00,
            'billingAddress': 'New Billing Address',
            'shippingAddress': 'New Shipping Address'
        }
        serializer = OrderSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('user', serializer.errors)

    def test_payment_serializer_valid_data(self):
        data = {
            'order': self.order.id,
            'gatewayTransactionId': 'New Transaction ID',
            'amount': 150.00,
            'paymentMethod': 'New Payment Method'
        }
        serializer = PaymentSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        payment = serializer.save()
        self.assertEqual(payment.order, self.order)
        self.assertEqual(payment.gatewayTransactionId, 'New Transaction ID')
        self.assertEqual(payment.amount, Decimal('150.00'))

    def test_payment_serializer_invalid_data(self):
        data = {
            'order': 'invalid',  # Invalid order ID
            'gatewayTransactionId': 'New Transaction ID',
            'amount': 150.00,
            'paymentMethod': 'New Payment Method'
        }
        serializer = PaymentSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('order', serializer.errors)

    def test_review_serializer_valid_data(self):
        data = {
            'product': self.product.id,
            'user': self.user.id,
            'rating': 4,
            'comment': 'New Comment'
        }
        serializer = ReviewSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        review = serializer.save()
        self.assertEqual(review.product, self.product)
        self.assertEqual(review.user, self.user)
        self.assertEqual(review.rating, 4)
        self.assertEqual(review.comment, 'New Comment')

    def test_review_serializer_invalid_data(self):
        data = {
            'product': 'invalid',  # Invalid product ID
            'user': self.user.id,
            'rating': 4,
            'comment': 'New Comment'
        }
        serializer = ReviewSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('product', serializer.errors)