from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.views.generic import TemplateView, CreateView

from .forms import CustomUserCreationForm, LearningPlanForm
from .models import LearningPlan, LearningResource, Exercise, Subscription
from .gemini import generate_learning_plan

class LandingPageView(TemplateView):
    template_name = 'landing_page.html'

class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        user = form.save(commit=False)
        free_subscription = Subscription.objects.get(name='Free')
        user.subscription = free_subscription
        user.save()
        login(self.request, user)
        return redirect(self.get_success_url())

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'

class SubscriptionPageView(TemplateView):
    template_name = "subscription.html"

@login_required
def home(request):
    user_subscription = request.user.subscription
    plans = LearningPlan.objects.filter(user=request.user).order_by('-created_at')

    can_create_plan = True
    if user_subscription and user_subscription.name == 'Free':
        if plans.count() >= 1:
            can_create_plan = False

    if request.method == 'POST' and can_create_plan:
        form = LearningPlanForm(request.POST)
        if form.is_valid():
            goal = form.cleaned_data['goal']
            duration_weeks = form.cleaned_data['duration_weeks']
            hours_per_week = form.cleaned_data['hours_per_week']

            plan_data = generate_learning_plan(goal, duration_weeks, hours_per_week)

            if plan_data and plan_data.get('weekly_plan'):
                learning_plan = LearningPlan.objects.create(
                    user=request.user,
                    title=plan_data.get('title', 'Generated Learning Plan'),
                    description=plan_data.get('description', '')
                )
                for week_data in plan_data['weekly_plan']:
                    for resource_data in week_data.get('resources', []):
                        LearningResource.objects.create(
                            plan=learning_plan,
                            title=resource_data.get('title'),
                            url=resource_data.get('url'),
                            resource_type=resource_data.get('type', 'article')
                        )
                    for exercise_data in week_data.get('exercises', []):
                        Exercise.objects.create(
                            plan=learning_plan,
                            question=exercise_data.get('question')
                        )
            return redirect('home')
    else:
        form = LearningPlanForm()

    context = {
        'form': form,
        'plans': plans,
        'can_create_plan': can_create_plan
    }
    return render(request, 'home.html', context)

@login_required
def upgrade_subscription(request):
    if request.method == 'POST':
        try:
            pro_subscription = Subscription.objects.get(name='Pro')
            request.user.subscription = pro_subscription
            request.user.save()
        except Subscription.DoesNotExist:
            # Handle case where 'Pro' subscription doesn't exist
            pass
    return redirect('subscription')
