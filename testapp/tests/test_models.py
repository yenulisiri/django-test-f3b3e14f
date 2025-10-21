from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import UserProfile, Product, CartItem, ShoppingCart, Order, Payment, Review
import uuid
from decimal import Decimal


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_user_profile_creation(self):
        profile = UserProfile.objects.create(user=self.user, address='123 Test St', phone='555-1234')
        self.assertEqual(str(profile), 'testuser')
        self.assertEqual(profile.address, '123 Test St')
        self.assertEqual(profile.phone, '555-1234')

    def test_product_creation(self):
        product = Product.objects.create(
            name='Test Product',
            description='Test description',
            images='image1.jpg,image2.jpg',
            price=19.99,
            stockLevel=10,
            vendor=self.user,
            category='Test Category',
            averageRating=4.5
        )
        self.assertEqual(str(product), 'Test Product')
        self.assertEqual(product.description, 'Test description')
        self.assertEqual(product.price, Decimal('19.99'))
        self.assertEqual(product.stockLevel, 10)
        self.assertEqual(product.vendor, self.user)
        self.assertEqual(product.category, 'Test Category')
        self.assertEqual(product.averageRating, Decimal('4.50'))

    def test_product_get_details(self):
        product = Product.objects.create(
            name='Test Product',
            description='Test description',
            images='image1.jpg,image2.jpg',
            price=19.99,
            stockLevel=10,
            vendor=self.user,
            category='Test Category',
            averageRating=4.5
        )
        details = product.getDetails()
        self.assertEqual(details['name'], 'Test Product')
        self.assertEqual(details['description'], 'Test description')
        self.assertEqual(details['price'], Decimal('19.99'))
        self.assertEqual(details['stockLevel'], 10)
        self.assertEqual(details['vendorId'], self.user.id)
        self.assertEqual(details['category'], 'Test Category')
        self.assertEqual(details['averageRating'], Decimal('4.50'))

    def test_product_update_stock(self):
        product = Product.objects.create(
            name='Test Product',
            description='Test description',
            images='image1.jpg,image2.jpg',
            price=19.99,
            stockLevel=10,
            vendor=self.user,
            category='Test Category'
        )
        product.updateStock(5)
        self.assertEqual(product.stockLevel, 15)
        product.updateStock(-2)
        self.assertEqual(product.stockLevel, 13)

    def test_cart_item_creation(self):
        cart_item = CartItem.objects.create(productId=uuid.uuid4(), quantity=2, priceAtTimeOfAdding=9.99)
        self.assertIn("Quantity: 2", str(cart_item))
        self.assertEqual(cart_item.quantity, 2)
        self.assertEqual(cart_item.priceAtTimeOfAdding, Decimal('9.99'))

    def test_cart_item_quantity_validation(self):
        with self.assertRaises(ValidationError):
            CartItem.objects.create(productId=uuid.uuid4(), quantity=0, priceAtTimeOfAdding=9.99)

    def test_shopping_cart_creation(self):
        cart = ShoppingCart.objects.create(user=self.user)
        self.assertEqual(str(cart), f"Cart for user: {self.user.username}")
        self.assertEqual(cart.totalAmount, 0.00)
        self.assertEqual(cart.items, [])

    def test_shopping_cart_add_item(self):
        cart = ShoppingCart.objects.create(user=self.user)
        product = Product.objects.create(name='Test Product', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        cart.addItem(product, 2)
        self.assertEqual(len(cart.items), 1)
        self.assertEqual(cart.items[0]['productId'], str(product.id))
        self.assertEqual(cart.items[0]['quantity'], 2)
        self.assertEqual(cart.totalAmount, 50.00)

        cart.addItem(product, 3)
        self.assertEqual(len(cart.items), 1)  # Still only one item
        self.assertEqual(cart.items[0]['quantity'], 5) # Quantity updated
        self.assertEqual(cart.totalAmount, 50.00)

    def test_shopping_cart_remove_item(self):
        cart = ShoppingCart.objects.create(user=self.user)
        product = Product.objects.create(name='Test Product', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        cart.addItem(product, 2)
        cart.removeItem(product)
        self.assertEqual(len(cart.items), 0)
        self.assertEqual(cart.totalAmount, 0.00)

    def test_shopping_cart_update_item_quantity(self):
        cart = ShoppingCart.objects.create(user=self.user)
        product = Product.objects.create(name='Test Product', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        cart.addItem(product, 2)
        cart.updateItemQuantity(product, 5)
        self.assertEqual(cart.items[0]['quantity'], 5)
        self.assertEqual(cart.totalAmount, 125.00)

    def test_shopping_cart_clear_cart(self):
        cart = ShoppingCart.objects.create(user=self.user)
        product = Product.objects.create(name='Test Product', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        cart.addItem(product, 2)
        cart.discountCode = 'TESTCODE'
        cart.clearCart()
        self.assertEqual(len(cart.items), 0)
        self.assertEqual(cart.totalAmount, 0.00)
        self.assertIsNone(cart.discountCode)

    def test_shopping_cart_update_total_amount(self):
        cart = ShoppingCart.objects.create(user=self.user)
        product1 = Product.objects.create(name='Product 1', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        product2 = Product.objects.create(name='Product 2', description='Test', images='img.jpg', price=10.00,
                                         vendor=self.user, category='Test')
        cart.addItem(product1, 2)
        cart.addItem(product2, 3)
        cart.update_total_amount()
        self.assertEqual(cart.totalAmount, 80.00)

    def test_order_creation(self):
        order = Order.objects.create(
            user=self.user,
            totalAmount=100.00,
            billingAddress='123 Billing St',
            shippingAddress='456 Shipping St'
        )
        self.assertIn(f"by {self.user.username}", str(order))
        self.assertEqual(order.totalAmount, 100.00)
        self.assertEqual(order.billingAddress, '123 Billing St')
        self.assertEqual(order.shippingAddress, '456 Shipping St')
        self.assertEqual(order.status, Order.OrderStatus.PENDING)

    def test_order_update_status(self):
        order = Order.objects.create(
            user=self.user,
            totalAmount=100.00,
            billingAddress='123 Billing St',
            shippingAddress='456 Shipping St'
        )
        order.updateStatus(Order.OrderStatus.SHIPPED)
        self.assertEqual(order.status, Order.OrderStatus.SHIPPED)

    def test_order_get_order_details(self):
        order = Order.objects.create(
            user=self.user,
            totalAmount=100.00,
            billingAddress='123 Billing St',
            shippingAddress='456 Shipping St'
        )
        details = order.getOrderDetails()
        self.assertEqual(details['userId'], self.user.id)
        self.assertEqual(details['totalAmount'], 100.00)
        self.assertEqual(details['billingAddress'], '123 Billing St')
        self.assertEqual(details['shippingAddress'], '456 Shipping St')
        self.assertEqual(details['paymentId'], None)

    def test_payment_creation(self):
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
        )
        self.assertIn(f"for Order #{order.id}", str(payment))
        self.assertEqual(payment.amount, 100.00)
        self.assertEqual(payment.paymentMethod, 'Credit Card')
        self.assertEqual(payment.status, Payment.PaymentStatus.PENDING)

    def test_payment_get_status(self):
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
            paymentMethod='Credit Card',
            status=Payment.PaymentStatus.SUCCESS
        )
        self.assertEqual(payment.getStatus(), Payment.PaymentStatus.SUCCESS)

    def test_review_creation(self):
        product = Product.objects.create(name='Test Product', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        review = Review.objects.create(
            product=product,
            user=self.user,
            rating=5,
            comment='Great product!'
        )
        self.assertIn(f"by {self.user.username} for {product.name}", str(review))
        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, 'Great product!')
        self.assertEqual(review.status, Review.ReviewStatus.PENDING)

    def test_review_submit(self):
        product = Product.objects.create(name='Test Product', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test', averageRating=0.00)
        review = Review.objects.create(
            product=product,
            user=self.user,
            rating=5,
            comment='Great product!'
        )
        review.submit()
        self.assertEqual(product.averageRating, 5.00)

    def test_review_moderate(self):
        product = Product.objects.create(name='Test Product', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test')
        review = Review.objects.create(
            product=product,
            user=self.user,
            rating=5,
            comment='Great product!'
        )
        review.moderate(Review.ReviewStatus.APPROVED)
        self.assertEqual(review.status, Review.ReviewStatus.APPROVED)

    def test_review_update_product_rating(self):
        product = Product.objects.create(name='Test Product', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test', averageRating=0.00)
        review1 = Review.objects.create(
            product=product,
            user=self.user,
            rating=4,
            comment='Good product!'
        )
        review2 = Review.objects.create(
            product=product,
            user=self.user,
            rating=5,
            comment='Great product!'
        )
        review1.update_product_rating()
        self.assertEqual(product.averageRating, 4.50)

        product2 = Product.objects.create(name='Test Product 2', description='Test', images='img.jpg', price=25.00,
                                         vendor=self.user, category='Test', averageRating=0.00)
        review1.product = product2
        review1.update_product_rating()
        self.assertEqual(product2.averageRating, 0.00)