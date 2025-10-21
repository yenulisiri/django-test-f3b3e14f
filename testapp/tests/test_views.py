from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Product, ShoppingCart, Order, Payment, Review, UserProfile
from rest_framework.authtoken.models import Token
from django.utils import timezone
from unittest.mock import patch
import uuid


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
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

    def test_user_registration(self):
        url = reverse('register')
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'newpass123',
            'first_name': 'First',
            'last_name': 'Last'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
        self.assertIn('message', response.data)
        self.assertEqual(response.data['message'], 'User registered successfully')
        self.assertEqual(User.objects.count(), 2)
        self.assertEqual(UserProfile.objects.count(), 1) # One profile created for default user from setUp

    def test_user_login(self):
        url = reverse('login')
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertIn('message', response.data)
        self.assertEqual(response.data['message'], 'Login successful')

    def test_user_logout(self):
        url = reverse('logout')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Logout successful')

    def test_product_list_create(self):
        url = reverse('product-list-create')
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
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 2) # Including default product
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_product_retrieve_update_destroy(self):
        url = reverse('product-retrieve-update-destroy', args=[self.product.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = {
            'name': 'Updated Product',
            'description': 'Updated Description',
            'images': 'updatedimage.jpg',
            'price': 39.99,
            'stockLevel': 30,
            'vendor': self.user.id,
            'category': 'Updated Category',
            'averageRating': 0.00
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, 'Updated Product')
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Product.objects.count(), 0)

    def test_shoppingcart_retrieve_update(self):
        url = reverse('shoppingcart-retrieve-update')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(ShoppingCart.objects.count(), 1)
        cart = ShoppingCart.objects.get(user=self.user)
        data = {
            'items': [{'productId': str(self.product.id), 'quantity': 3, 'priceAtTimeOfAdding': str(self.product.price)}],
            'discountCode': 'SUMMER20'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cart.refresh_from_db()
        self.assertEqual(len(cart.items), 1)
        self.assertEqual(cart.items[0]['quantity'], 3)
        self.assertEqual(cart.discountCode, 'SUMMER20')

    def test_add_item_to_cart(self):
        url = reverse('add-item-to-cart', args=[self.product.id])
        data = {'quantity': 2}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cart = ShoppingCart.objects.get(user=self.user)
        self.assertEqual(len(cart.items), 1)
        self.assertEqual(cart.items[0]['quantity'], 2)

    def test_remove_item_from_cart(self):
        cart = ShoppingCart.objects.create(user=self.user)
        product = Product.objects.create(name='Test Product 2', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        cart.addItem(product, 2)
        url = reverse('remove-item-from-cart', args=[product.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cart.refresh_from_db()
        self.assertEqual(len(cart.items), 0)

    def test_update_item_quantity(self):
        cart = ShoppingCart.objects.create(user=self.user)
        product = Product.objects.create(name='Test Product 2', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        cart.addItem(product, 2)
        url = reverse('update-item-quantity', args=[product.id])
        data = {'quantity': 5}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        cart.refresh_from_db()
        self.assertEqual(cart.items[0]['quantity'], 5)

    def test_clear_cart(self):
        cart = ShoppingCart.objects.create(user=self.user)
        product = Product.objects.create(name='Test Product 2', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        cart.addItem(product, 2)
        url = reverse('clear-cart')
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        cart.refresh_from_db()
        self.assertEqual(len(cart.items), 0)

    def test_order_list_create(self):
        url = reverse('order-list-create')
        data = {
            'totalAmount': 150.00,
            'billingAddress': 'New Billing Address',
            'shippingAddress': 'New Shipping Address'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.user, self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_order_retrieve_update_destroy(self):
        order = Order.objects.create(
            user=self.user,
            totalAmount=100.00,
            billingAddress='123 Billing St',
            shippingAddress='456 Shipping St'
        )
        url = reverse('order-retrieve-update-destroy', args=[order.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = {
            'totalAmount': 200.00,
            'billingAddress': 'Updated Billing Address',
            'shippingAddress': 'Updated Shipping Address'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        order.refresh_from_db()
        self.assertEqual(order.totalAmount, 200.00)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Order.objects.count(), 0)

    def test_payment_create(self):
        order = Order.objects.create(
            user=self.user,
            totalAmount=100.00,
            billingAddress='123 Billing St',
            shippingAddress='456 Shipping St'
        )
        url = reverse('payment-create')
        data = {
            'order': order.id,
            'gatewayTransactionId': 'New Transaction ID',
            'amount': 150.00,
            'paymentMethod': 'New Payment Method'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Payment.objects.count(), 1)

    def test_payment_retrieve_update_destroy(self):
        order = Order.objects.create(
            user=self.user,
            totalAmount=100.00,
            billingAddress='123 Billing St',
            shippingAddress='456 Shipping St'
        )
        payment = Payment.objects.create(
            order=order,
            gatewayTransactionId='12345',
            amount=100.00,
            paymentMethod='Credit Card'