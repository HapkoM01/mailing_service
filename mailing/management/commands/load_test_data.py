from django.core.management.base import BaseCommand
from django.core.management import call_command
from mailing.models import Client, Message, Mailing, MailingAttempt


class Command(BaseCommand):
    help = 'Загрузка тестовых данных из фикстур'

    def handle(self, *args, **options):
        self.stdout.write('Загружаем тестовые данные...')

        # Очистка существующих данных
        self.stdout.write('Очищаем старые данные...')
        Client.objects.all().delete()
        Message.objects.all().delete()
        Mailing.objects.all().delete()
        MailingAttempt.objects.all().delete()

        # Загрузка фикстур
        fixtures = [
            'mailing/fixtures/clients.json',
            'mailing/fixtures/messages.json',
            'mailing/fixtures/mailings.json',
        ]

        for fixture in fixtures:
            try:
                call_command('loaddata', fixture)
                self.stdout.write(f'✅ Загружено: {fixture}')
            except Exception as e:
                self.stdout.write(f'❌ Ошибка загрузки {fixture}: {e}')

        self.stdout.write(self.style.SUCCESS(
            f'✅ Загрузка завершена!\n'
            f'Клиентов: {Client.objects.count()}\n'
            f'Сообщений: {Message.objects.count()}\n'
            f'Рассылок: {Mailing.objects.count()}'
        ))
