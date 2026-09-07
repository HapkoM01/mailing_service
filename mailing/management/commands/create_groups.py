from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from mailing.models import Mailing


class Command(BaseCommand):
    help = 'Создание групп и прав для рассылок'

    def handle(self, *args, **options):
        self.stdout.write('Создаем группы и права...')

        # Группа "Менеджер"
        manager_group, created = Group.objects.get_or_create(name='Менеджер')

        # Права для менеджера
        content_type = ContentType.objects.get_for_model(Mailing)
        permissions = Permission.objects.filter(
            content_type=content_type,
            codename__in=['can_disable_mailing', 'can_view_all_mailings']
        )
        manager_group.permissions.set(permissions)

        if created:
            self.stdout.write('✅ Группа "Менеджер" создана')
        else:
            self.stdout.write('🔄 Группа "Менеджер" уже существует')

        self.stdout.write(self.style.SUCCESS('✅ Готово!'))
