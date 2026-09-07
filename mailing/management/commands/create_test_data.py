from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from mailing.models import Client, Message, Mailing, MailingAttempt

User = get_user_model()


class Command(BaseCommand):
    help = 'Создание тестовых данных для рассылок'

    def handle(self, *args, **options):
        self.stdout.write('Создаем тестовые данные...')

        # Получаем пользователя
        user = User.objects.first()
        if not user:
            self.stdout.write(self.style.ERROR('❌ Пользователь не найден. Сначала создайте суперпользователя.'))
            return

        self.stdout.write(f'Пользователь: {user.email}')

        # Очистка старых данных
        self.stdout.write('Очищаем старые данные...')
        Client.objects.all().delete()
        Message.objects.all().delete()
        Mailing.objects.all().delete()
        MailingAttempt.objects.all().delete()

        # 1. Создаем клиентов
        self.stdout.write('Создаем клиентов...')
        clients_data = [
            {'email': 'client1@example.com', 'full_name': 'Иванов Иван Иванович', 'comment': 'Первый клиент'},
            {'email': 'client2@example.com', 'full_name': 'Петров Петр Петрович', 'comment': 'Второй клиент'},
            {'email': 'client3@example.com', 'full_name': 'Сидоров Сидор Сидорович', 'comment': 'Третий клиент'},
            {'email': 'client4@example.com', 'full_name': 'Козлова Анна Сергеевна', 'comment': 'Четвертый клиент'},
        ]

        clients = []
        for data in clients_data:
            client = Client.objects.create(
                email=data['email'],
                full_name=data['full_name'],
                comment=data['comment'],
                owner=user
            )
            clients.append(client)
            self.stdout.write(f'  ✅ {client.full_name} ({client.email})')

        # 2. Создаем сообщения
        self.stdout.write('\nСоздаем сообщения...')
        messages_data = [
            {
                'subject': 'Добро пожаловать!',
                'body': 'Здравствуйте!\n\nДобро пожаловать в наш сервис рассылок!\n\nС уважением,\nКоманда Mailing Service'
            },
            {
                'subject': 'Новости компании',
                'body': 'Уважаемые клиенты!\n\nМы рады сообщить вам последние новости нашей компании...\n\nС уважением,\nКоманда Mailing Service'
            },
            {
                'subject': 'Специальное предложение',
                'body': 'Только для вас! Специальное предложение со скидкой 20%.\n\nУспейте воспользоваться!\n\nС уважением,\nКоманда Mailing Service'
            },
        ]

        messages = []
        for data in messages_data:
            message = Message.objects.create(
                subject=data['subject'],
                body=data['body'],
                owner=user
            )
            messages.append(message)
            self.stdout.write(f'  ✅ {message.subject}')

        # 3. Создаем рассылки
        self.stdout.write('\nСоздаем рассылки...')
        now = timezone.now()

        # Активная рассылка (уже запущена)
        mailing1 = Mailing.objects.create(
            start_time=now - timedelta(minutes=30),
            end_time=now + timedelta(days=1),
            message=messages[0],
            owner=user,
            is_active=True
        )
        mailing1.recipients.set(clients[:2])
        mailing1.update_status()
        self.stdout.write(f'  ✅ Рассылка #{mailing1.id}: {mailing1.get_status_display()} - {mailing1.message.subject}')

        # Рассылка на будущее
        mailing2 = Mailing.objects.create(
            start_time=now + timedelta(days=1),
            end_time=now + timedelta(days=3),
            message=messages[1],
            owner=user,
            is_active=True
        )
        mailing2.recipients.set(clients)
        mailing2.update_status()
        self.stdout.write(f'  ✅ Рассылка #{mailing2.id}: {mailing2.get_status_display()} - {mailing2.message.subject}')

        # Рассылка в прошлом (завершена)
        mailing3 = Mailing.objects.create(
            start_time=now - timedelta(days=3),
            end_time=now - timedelta(days=1),
            message=messages[2],
            owner=user,
            is_active=False
        )
        mailing3.recipients.set(clients[:3])
        mailing3.update_status()
        self.stdout.write(f'  ✅ Рассылка #{mailing3.id}: {mailing3.get_status_display()} - {mailing3.message.subject}')

        # 4. Создаем попытки отправки (для статистики)
        self.stdout.write('\nСоздаем попытки отправки...')
        attempts_data = [
            {'mailing': mailing1, 'client': clients[0], 'status': 'success', 'response': 'Письмо отправлено успешно'},
            {'mailing': mailing1, 'client': clients[1], 'status': 'failed', 'response': 'Ошибка: неверный email'},
            {'mailing': mailing3, 'client': clients[0], 'status': 'success', 'response': 'Письмо отправлено успешно'},
            {'mailing': mailing3, 'client': clients[1], 'status': 'success', 'response': 'Письмо отправлено успешно'},
            {'mailing': mailing3, 'client': clients[2], 'status': 'failed', 'response': 'Ошибка: таймаут соединения'},
        ]

        for data in attempts_data:
            MailingAttempt.objects.create(
                mailing=data['mailing'],
                client=data['client'],
                status=data['status'],
                server_response=data['response']
            )
        self.stdout.write(f'  ✅ Создано {len(attempts_data)} попыток отправки')

        # Итог
        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Загрузка завершена!\n'
            f'  Клиентов: {Client.objects.count()}\n'
            f'  Сообщений: {Message.objects.count()}\n'
            f'  Рассылок: {Mailing.objects.count()}\n'
            f'  Попыток отправки: {MailingAttempt.objects.count()}'
        ))
