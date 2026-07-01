from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Category, Product, Order, OrderItem
from .cart import Cart

class ShopTestCases(TestCase):
    def setUp(self):
        # Create categories
        self.category_clock = Category.objects.create(name="Resin Clock", slug="resin-clock")
        self.category_hamper = Category.objects.create(name="Gift Hampers", slug="gift-hampers")

        # Create products
        self.product_clock = Product.objects.create(
            category=self.category_clock,
            name="Oceanic Resin Clock",
            slug="oceanic-resin-clock",
            description="Beautiful clock",
            price=Decimal("3499.00"),
            image_url="http://example.com/clock.jpg"
        )
        self.product_hamper = Product.objects.create(
            category=self.category_hamper,
            name="Spa Hamper",
            slug="spa-hamper",
            description="Luxury spa package",
            price=Decimal("2499.00"),
            image_url="http://example.com/hamper.jpg"
        )

        # Create user
        self.username = "testcustomer"
        self.password = "Secr3tP@ssw0rd!"
        self.user = User.objects.create_user(username=self.username, password=self.password)

    def test_models_creation(self):
        self.assertEqual(self.category_clock.name, "Resin Clock")
        self.assertEqual(self.product_clock.name, "Oceanic Resin Clock")
        self.assertEqual(self.product_clock.price, Decimal("3499.00"))

    def test_product_list_view(self):
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Oceanic Resin Clock")
        self.assertContains(response, "Spa Hamper")
        self.assertIn('resin_clocks', response.context)
        self.assertEqual(list(response.context['resin_clocks']), [self.product_clock])
        self.assertContains(response, 'id="resin-clocks-showcase"')
        self.assertIn('gift_hampers', response.context)
        self.assertEqual(list(response.context['gift_hampers']), [self.product_hamper])
        self.assertContains(response, 'id="gift-hampers-showcase"')

    def test_product_list_category_filter_view(self):
        response = self.client.get(reverse('product_list_by_category', kwargs={'category_slug': 'resin-clock'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Oceanic Resin Clock")
        self.assertNotContains(response, "Spa Hamper")

    def test_product_detail_view(self):
        response = self.client.get(reverse('product_detail', kwargs={'slug': 'oceanic-resin-clock'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Oceanic Resin Clock")
        self.assertContains(response, "Beautiful clock")

    def test_cart_session_operations(self):
        # View cart initially empty
        response = self.client.get(reverse('cart_detail'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your cart is empty")

        # Add item
        self.client.post(reverse('cart_add', kwargs={'product_id': self.product_clock.id}), {'quantity': 2})
        session = self.client.session
        self.assertIn('cart', session)
        self.assertEqual(session['cart'][str(self.product_clock.id)]['quantity'], 2)

        # Check cart details view lists product
        response = self.client.get(reverse('cart_detail'))
        self.assertContains(response, "Oceanic Resin Clock")
        self.assertContains(response, "₹6998") # 2 * 3499

        # Remove item
        self.client.post(reverse('cart_remove', kwargs={'product_id': self.product_clock.id}))
        session = self.client.session
        self.assertNotIn(str(self.product_clock.id), session['cart'])

    def test_checkout_requires_login(self):
        # Trying to access checkout anonymous redirects to login
        response = self.client.get(reverse('checkout'))
        self.assertRedirects(response, f"/login/?next={reverse('checkout')}")

    def test_successful_checkout_authorized(self):
        # Login
        self.assertTrue(self.client.login(username=self.username, password=self.password))

        # Add to cart
        self.client.post(reverse('cart_add', kwargs={'product_id': self.product_clock.id}), {'quantity': 1})
        self.client.post(reverse('cart_add', kwargs={'product_id': self.product_hamper.id}), {'quantity': 1})

        # Submit checkout shipping form
        checkout_data = {
            'first_name': 'Jane',
            'last_name': 'Doe',
            'email': 'jane.doe@example.com',
            'address': '456 Birch Lane',
            'city': 'Forest City',
            'zip_code': '54321',
        }
        response = self.client.post(reverse('checkout'), checkout_data)
        
        # Should redirect to success order page
        orders = Order.objects.filter(user=self.user)
        self.assertEqual(orders.count(), 1)
        order = orders.first()
        self.assertEqual(order.first_name, 'Jane')
        self.assertEqual(order.total_price, Decimal('5998.00')) # 3499 + 2499
        self.assertRedirects(response, reverse('order_success', kwargs={'order_id': order.id}))

        # Assert cart cleared after order (will be empty dict due to context processor running on redirect)
        session = self.client.session
        self.assertEqual(len(session.get('cart', {})), 0)

    def test_cod_checkout_authorized(self):
        # Login
        self.assertTrue(self.client.login(username=self.username, password=self.password))

        # Add to cart
        self.client.post(reverse('cart_add', kwargs={'product_id': self.product_clock.id}), {'quantity': 1})

        # Submit checkout shipping form with Cash on Delivery
        checkout_data = {
            'first_name': 'Jane',
            'last_name': 'Doe',
            'email': 'jane.doe@example.com',
            'address': '456 Birch Lane',
            'city': 'Forest City',
            'zip_code': '54321',
            'payment_method': 'Cash on Delivery',
        }
        response = self.client.post(reverse('checkout'), checkout_data)
        
        # Should redirect to success order page
        orders = Order.objects.filter(user=self.user, payment_method='Cash on Delivery')
        self.assertEqual(orders.count(), 1)
        order = orders.first()
        self.assertEqual(order.first_name, 'Jane')
        self.assertFalse(order.is_paid) # Cash on delivery should be unpaid initially
        self.assertRedirects(response, reverse('order_success', kwargs={'order_id': order.id}))

    def test_buy_now_operation(self):
        # Login first so checkout page loads with 200 OK after redirection
        self.assertTrue(self.client.login(username=self.username, password=self.password))
        
        # Submit POST request with buy_now=True
        response = self.client.post(
            reverse('cart_add', kwargs={'product_id': self.product_clock.id}),
            {'quantity': 1, 'buy_now': 'True'}
        )
        # Should redirect to checkout URL
        self.assertRedirects(response, reverse('checkout'))

    def test_signup_success_with_simple_credentials(self):
        # Successful sign up with simple username and password
        signup_data = {
            'username': 'new_user_123',
            'password1': '1234',
            'password2': '1234'
        }
        response = self.client.post(reverse('signup'), signup_data)
        self.assertRedirects(response, reverse('product_list'))
        # Check user was created
        self.assertTrue(User.objects.filter(username='new_user_123').exists())

    def test_signup_fails_with_invalid_username_characters(self):
        # Sign up fails if username contains non-alphanumeric/non-underscore characters (like '@')
        signup_data = {
            'username': 'invalid@user',
            'password1': '1234',
            'password2': '1234'
        }
        response = self.client.post(reverse('signup'), signup_data)
        # Should render signup page with errors
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Username can only contain letters, numbers, and underscores")
        self.assertFalse(User.objects.filter(username='invalid@user').exists())

    def test_signup_fails_with_too_short_password(self):
        # Sign up fails if password is less than 4 characters (e.g. 3 characters)
        signup_data = {
            'username': 'short_pass_user',
            'password1': '123',
            'password2': '123'
        }
        response = self.client.post(reverse('signup'), signup_data)
        # Should render signup page with errors
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "at least 4 characters")
        self.assertFalse(User.objects.filter(username='short_pass_user').exists())



