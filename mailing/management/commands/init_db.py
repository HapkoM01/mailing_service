from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from mailing.models import Client, Message, Mailing, MailingAttempt

User = get_user_model()


class Command(BaseCommand):
    help = 'Полная инициализация базы данных с тестовыми данными'

    def handle(self, *args, **options):
        self.stdout.write('🚀 Инициализация базы данных...')

        # 1. Создаем суперпользователя
        email = 'admin@example.com'
        password = 'admin123'
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'first_name': 'Admin',
                'last_name': 'User',
                'is_active': True,
                'is_staff': True,
                'is_superuser': True,
                'is_email_verified': True,
            }
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS(f'✅ Создан пользователь: {email} / {password}'))

        # 2. Создаем клиентов
        clients = []
        for i, name in enumerate(['Иванов Иван', 'Петров Петр', 'Сидоров Сидор']):
            client, _ = Client.objects.get_or_create(
                email=f'client{i+1}@example.com',
                owner=user,
                defaults={'full_name': name, 'comment': f'Тестовый клиент {i+1}'}
            )
            clients.append(client)
        self.stdout.write(f'✅ Создано {len(clients)} клиентов')

        # 3. Создаем сообщения
        messages = []
        for subject, body in [
            ('Приветствие', 'Добро пожаловать в Mailing Service!'),
            ('Новости', 'Мы обновили наш сервис...'),
            ('Спецпредложение', 'Скидка 20% для вас!'),
        ]:
            msg, _ = Message.objects.get_or_create(
                subject=subject,
                owner=user,
                defaults={'body': body}
            )
            messages.append(msg)
        self.stdout.write(f'✅ Создано {len(messages)} сообщений')

        # 4. Создаем рассылки
        now = timezone.now()
        mailings_data = [
            {'start': now - timedelta(hours=1), 'end': now + timedelta(days=1), 'msg': messages[0], 'recipients': clients[:2], 'active': True},
            {'start': now + timedelta(days=1), 'end': now + timedelta(days=3), 'msg': messages[1], 'recipients': clients, 'active': True},
            {'start': now - timedelta(days=3), 'end': now - timedelta(days=1), 'msg': messages[2], 'recipients': clients[:2], 'active': False},
        ]

        for data in mailings_data:
            mailing, created = Mailing.objects.get_or_create(
                message=data['msg'],
                owner=user,
                start_time=data['start'],
                end_time=data['end'],
                defaults={'is_active': data['active']}
            )
            if created:
                mailing.recipients.set(data['recipients'])
                mailing.update_status()
        self.stdout.write('✅ Созданы рассылки')

        # 5. Создаем попытки
        mailing = Mailing.objects.filter(owner=user).first()
        if mailing:
            for client in clients[:2]:
                MailingAttempt.objects.get_or_create(
                    mailing=mailing,
                    client=client,
                    defaults={
                        'status': 'success',
                        'server_response': 'Письмо отправлено успешно'
                    }
                )
            self.stdout.write('✅ Созданы попытки отправки')

        self.stdout.write(self.style.SUCCESS('\n✅ Инициализация завершена!'))
        self.stdout.write(f'   👤 Логин: {email}')
        self.stdout.write(f'   🔑 Пароль: {password}')
