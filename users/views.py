from django.shortcuts import render, redirect
from django.views.generic import CreateView, UpdateView
from django.contrib.auth.views import LoginView
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.core.mail import send_mail
from django.conf import settings
from django.utils.crypto import get_random_string
from django.urls import reverse
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm
from .models import User


class UserRegistrationView(CreateView):
    model = User
    form_class = UserRegistrationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        response = super().form_valid(form)
        token = get_random_string(50)
        user = self.object
        user.email_verification_token = token
        user.save()

        try:
            verify_url = self.request.build_absolute_uri(
                reverse('users:verify_email', kwargs={'token': token})
            )
            send_mail(
                subject='Подтверждение email',
                message=f'Здравствуйте, {user.first_name}!\n\n'
                        f'Для подтверждения email, перейдите по ссылке:\n{verify_url}\n\n'
                        f'С уважением,\nКоманда Mailing Service',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
            messages.success(self.request, 'Регистрация прошла успешно! Проверьте почту.')
        except Exception:
            messages.warning(self.request, 'Регистрация прошла успешно, но письмо не было отправлено.')

        return response


def verify_email(request, token):
    try:
        user = User.objects.get(email_verification_token=token, is_email_verified=False)
        user.is_email_verified = True
        user.is_active = True
        user.email_verification_token = ''
        user.save()
        messages.success(request, 'Email успешно подтвержден!')
    except User.DoesNotExist:
        messages.error(request, 'Неверная ссылка подтверждения.')
    return redirect('users:login')


class UserLoginView(LoginView):
    form_class = UserLoginForm
    template_name = 'users/login.html'

    def form_valid(self, form):
        user = form.get_user()
        if not user.is_email_verified:
            messages.error(self.request, 'Email не подтвержден. Проверьте почту.')
            return redirect('users:login')
        messages.success(self.request, f'Добро пожаловать, {user.get_full_name()}!')
        return super().form_valid(form)


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('users:login')


class UserProfileUpdateView(UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = 'users/profile.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse_lazy('users:profile')

    def form_valid(self, form):
        messages.success(self.request, 'Профиль обновлен!')
        return super().form_valid(form)
