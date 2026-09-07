from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.db.models import Count, Q
from django.utils import timezone
from .models import Client, Message, Mailing, MailingAttempt
from .forms import ClientForm, MessageForm, MailingForm, MailingSendForm
from .services import MailingService


class DashboardView(LoginRequiredMixin, TemplateView):
    """Главная страница со статистикой"""
    template_name = 'mailing/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        now = timezone.now()

        # Кеширование статистики для главной страницы
        cache_key = f'dashboard_stats_{user.id}'
        stats = cache.get(cache_key)

        if stats is None:
            # Для обычного пользователя - только его данные
            if user.has_perm('mailing.can_view_all_mailings'):
                # Менеджер видит все
                mailings = Mailing.objects.all()
                clients = Client.objects.all()
                messages_all = Message.objects.all()
                attempts = MailingAttempt.objects.all()
            else:
                # Обычный пользователь видит только свои
                mailings = Mailing.objects.filter(owner=user)
                clients = Client.objects.filter(owner=user)
                messages_all = Message.objects.filter(owner=user)
                attempts = MailingAttempt.objects.filter(mailing__owner=user)

            stats = {
                'total_mailings': mailings.count(),
                'active_mailings': mailings.filter(
                    is_active=True,
                    start_time__lte=now,
                    end_time__gte=now,
                    status=Mailing.Status.STARTED
                ).count(),
                'total_clients': clients.count(),
                'total_messages': messages_all.count(),
                'success_attempts': attempts.filter(status=MailingAttempt.Status.SUCCESS).count(),
                'failed_attempts': attempts.filter(status=MailingAttempt.Status.FAILED).count(),
                'recent_mailings': mailings.order_by('-created_at')[:5],
            }
            cache.set(cache_key, stats, timeout=300)  # Кеш на 5 минут

        context.update(stats)
        return context


# ==================== КЛИЕНТЫ ====================

class ClientListView(LoginRequiredMixin, ListView):
    """Список клиентов текущего пользователя"""
    model = Client
    template_name = 'mailing/client_list.html'
    context_object_name = 'clients'

    def get_queryset(self):
        user = self.request.user
        # Менеджеры видят всех, обычные пользователи - только своих
        if user.has_perm('mailing.can_view_all_mailings'):
            return Client.objects.all()
        return Client.objects.filter(owner=user)


class ClientCreateView(LoginRequiredMixin, CreateView):
    """Создание клиента"""
    model = Client
    form_class = ClientForm
    template_name = 'mailing/client_form.html'
    success_url = reverse_lazy('mailing:client_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, '✅ Клиент добавлен!')
        # Очищаем кеш дашборда, чтобы статистика обновилась
        cache.delete(f'dashboard_stats_{self.request.user.id}')
        return super().form_valid(form)


class ClientUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Редактирование клиента"""
    model = Client
    form_class = ClientForm
    template_name = 'mailing/client_form.html'
    success_url = reverse_lazy('mailing:client_list')

    def test_func(self):
        """Проверка прав: владелец или менеджер"""
        client = self.get_object()
        user = self.request.user
        return user == client.owner or user.has_perm('mailing.can_view_all_mailings')

    def form_valid(self, form):
        messages.success(self.request, '✅ Клиент обновлен!')
        cache.delete(f'dashboard_stats_{self.request.user.id}')
        return super().form_valid(form)


class ClientDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Удаление клиента"""
    model = Client
    template_name = 'mailing/client_confirm_delete.html'
    success_url = reverse_lazy('mailing:client_list')

    def test_func(self):
        """Проверка прав: владелец или менеджер"""
        client = self.get_object()
        user = self.request.user
        return user == client.owner or user.has_perm('mailing.can_view_all_mailings')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, '✅ Клиент удален!')
        cache.delete(f'dashboard_stats_{request.user.id}')
        return super().delete(request, *args, **kwargs)


# ==================== СООБЩЕНИЯ ====================

class MessageListView(LoginRequiredMixin, ListView):
    """Список сообщений текущего пользователя"""
    model = Message
    template_name = 'mailing/message_list.html'
    context_object_name = 'messages'

    def get_queryset(self):
        user = self.request.user
        if user.has_perm('mailing.can_view_all_mailings'):
            return Message.objects.all()
        return Message.objects.filter(owner=user)


class MessageCreateView(LoginRequiredMixin, CreateView):
    """Создание сообщения"""
    model = Message
    form_class = MessageForm
    template_name = 'mailing/message_form.html'
    success_url = reverse_lazy('mailing:message_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, '✅ Сообщение создано!')
        cache.delete(f'dashboard_stats_{self.request.user.id}')
        return super().form_valid(form)


class MessageUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Редактирование сообщения"""
    model = Message
    form_class = MessageForm
    template_name = 'mailing/message_form.html'
    success_url = reverse_lazy('mailing:message_list')

    def test_func(self):
        message = self.get_object()
        user = self.request.user
        return user == message.owner or user.has_perm('mailing.can_view_all_mailings')

    def form_valid(self, form):
        messages.success(self.request, '✅ Сообщение обновлено!')
        cache.delete(f'dashboard_stats_{self.request.user.id}')
        return super().form_valid(form)


class MessageDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Удаление сообщения"""
    model = Message
    template_name = 'mailing/message_confirm_delete.html'
    success_url = reverse_lazy('mailing:message_list')

    def test_func(self):
        message = self.get_object()
        user = self.request.user
        return user == message.owner or user.has_perm('mailing.can_view_all_mailings')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, '✅ Сообщение удалено!')
        cache.delete(f'dashboard_stats_{request.user.id}')
        return super().delete(request, *args, **kwargs)


# ==================== РАССЫЛКИ ====================

class MailingListView(LoginRequiredMixin, ListView):
    """Список рассылок"""
    model = Mailing
    template_name = 'mailing/mailing_list.html'
    context_object_name = 'mailings'

    def get_queryset(self):
        user = self.request.user
        if user.has_perm('mailing.can_view_all_mailings'):
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Обновляем статусы всех рассылок при просмотре списка
        for mailing in context['mailings']:
            mailing.update_status()
        return context


class MailingDetailView(LoginRequiredMixin, DetailView):
    """Детальный просмотр рассылки"""
    model = Mailing
    template_name = 'mailing/mailing_detail.html'
    context_object_name = 'mailing'

    def get_queryset(self):
        user = self.request.user
        if user.has_perm('mailing.can_view_all_mailings'):
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=user)

    def get_object(self, queryset=None):
        """Обновляем статус при просмотре"""
        obj = super().get_object(queryset)
        obj.update_status()
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Получаем статистику из кеша
        context['stats'] = MailingService.get_mailing_stats(self.object.id)
        context['attempts'] = MailingAttempt.objects.filter(
            mailing=self.object
        ).order_by('-attempt_time')[:20]
        return context


class MailingCreateView(LoginRequiredMixin, CreateView):
    """Создание рассылки"""
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailing_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.owner = self.request.user
        form.instance.update_status()
        messages.success(self.request, '✅ Рассылка создана!')
        return super().form_valid(form)


class MailingUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Редактирование рассылки"""
    model = Mailing
    form_class = MailingForm
    template_name = 'mailing/mailing_form.html'
    success_url = reverse_lazy('mailing:mailing_list')

    def test_func(self):
        mailing = self.get_object()
        user = self.request.user
        # Владелец или менеджер с правом отключения
        return user == mailing.owner or user.has_perm('mailing.can_disable_mailing')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.update_status()
        # Очищаем кеш при обновлении
        MailingService.clear_mailing_cache(self.object.id)
        cache.delete(f'dashboard_stats_{self.request.user.id}')
        messages.success(self.request, '✅ Рассылка обновлена!')
        return super().form_valid(form)


class MailingDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Удаление рассылки"""
    model = Mailing
    template_name = 'mailing/mailing_confirm_delete.html'
    success_url = reverse_lazy('mailing:mailing_list')

    def test_func(self):
        mailing = self.get_object()
        user = self.request.user
        return user == mailing.owner

    def delete(self, request, *args, **kwargs):
        mailing = self.get_object()
        MailingService.clear_mailing_cache(mailing.id)
        cache.delete(f'dashboard_stats_{request.user.id}')
        messages.success(request, '✅ Рассылка удалена!')
        return super().delete(request, *args, **kwargs)


# ==================== ОТПРАВКА РАССЫЛКИ ====================

@login_required
def send_mailing(request, pk):
    """Ручной запуск рассылки"""
    mailing = get_object_or_404(Mailing, id=pk)

    # Проверка прав: владелец или менеджер с правом отключения
    if not (request.user == mailing.owner or request.user.has_perm('mailing.can_disable_mailing')):
        messages.error(request, '⛔ У вас нет прав для запуска этой рассылки.')
        return redirect('mailing:mailing_detail', pk=pk)

    # Обновляем статус перед проверкой
    mailing.update_status()

    if request.method == 'POST':
        form = MailingSendForm(request.POST)
        if form.is_valid():
            # Проверяем, можно ли отправлять
            if not mailing.can_send():
                messages.error(
                    request,
                    f'⛔ Рассылка не может быть отправлена.\n'
                    f'Текущий статус: {mailing.get_status_display()}\n'
                    f'Разрешенный период: {mailing.start_time} - {mailing.end_time}'
                )
                return redirect('mailing:mailing_detail', pk=pk)

            # Запускаем отправку
            success, message = MailingService.send_mailing(pk)
            if success:
                messages.success(request, f'✅ {message}')
                # Очищаем кеш статистики
                cache.delete(f'dashboard_stats_{request.user.id}')
            else:
                messages.error(request, f'❌ {message}')
            return redirect('mailing:mailing_detail', pk=pk)
    else:
        form = MailingSendForm()

    return render(request, 'mailing/mailing_send.html', {
        'mailing': mailing,
        'form': form,
    })
