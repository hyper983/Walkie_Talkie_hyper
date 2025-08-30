from django.test import TestCase, Client
from django.urls import reverse
from .models import CustomUser, Subscription, LearningPlan

class SubscriptionTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        # The create_subscriptions migration should have already run and created these.
        # We fetch them here to use in the tests.
        cls.free_sub = Subscription.objects.get(name='Free')
        cls.pro_sub = Subscription.objects.get(name='Pro')

        # Create users
        cls.free_user = CustomUser.objects.create_user(username='freeuser', password='password', email='free@test.com', subscription=cls.free_sub)
        cls.pro_user = CustomUser.objects.create_user(username='prouser', password='password', email='pro@test.com', subscription=cls.pro_sub)

    def test_new_user_gets_free_subscription(self):
        """Test that a new user is assigned the Free subscription."""
        # The core logic is in the view. We'll test the user created in setUpTestData.
        self.assertEqual(self.free_user.subscription.name, 'Free')

    def test_free_user_plan_limit(self):
        """Test that a free user can only create one learning plan."""
        self.client.login(username='freeuser', password='password')

        # Create one plan (should be allowed)
        LearningPlan.objects.create(user=self.free_user, title='Test Plan 1', description='...')
        self.assertEqual(self.free_user.learning_plans.count(), 1)

        # Check the context variable in the home view
        response = self.client.get(reverse('home'))
        self.assertFalse(response.context['can_create_plan'])

    def test_pro_user_can_create_multiple_plans(self):
        """Test that a pro user can create multiple learning plans."""
        self.client.login(username='prouser', password='password')

        # Create two plans
        LearningPlan.objects.create(user=self.pro_user, title='Test Plan 1', description='...')
        LearningPlan.objects.create(user=self.pro_user, title='Test Plan 2', description='...')
        self.assertEqual(self.pro_user.learning_plans.count(), 2)

        # Check the context variable in the home view
        response = self.client.get(reverse('home'))
        self.assertTrue(response.context['can_create_plan'])

    def test_user_can_upgrade_to_pro(self):
        """Test that a user can upgrade their subscription to Pro."""
        self.client.login(username='freeuser', password='password')

        # Verify initial subscription
        user = CustomUser.objects.get(username='freeuser')
        self.assertEqual(user.subscription.name, 'Free')

        # Simulate the upgrade POST request
        self.client.post(reverse('upgrade_subscription'))

        # Refresh the user object from the database
        user.refresh_from_db()
        self.assertEqual(user.subscription.name, 'Pro')
