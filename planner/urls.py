from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import RegisterView, CustomLoginView, home, LandingPageView, SubscriptionPageView, upgrade_subscription

urlpatterns = [
    path('', LandingPageView.as_view(), name='landing_page'),
    path('home/', home, name='home'),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='landing_page'), name='logout'),
    path('subscription/', SubscriptionPageView.as_view(), name='subscription'),
    path('upgrade/', upgrade_subscription, name='upgrade_subscription'),
]
