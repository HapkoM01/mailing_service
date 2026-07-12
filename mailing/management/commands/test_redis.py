from django.core.management.base import BaseCommand
from django.core.cache import cache
import time


class Command(BaseCommand):
    help = 'Тестирование Redis кеширования'

    def handle(self, *args, **options):
        self.stdout.write('=== Тестирование Redis ===')

        # Тест 1: Запись в кеш
        self.stdout.write('1. Запись в кеш...')
        try:
            cache.set('test_key', 'Hello Redis!', timeout=60)
            self.stdout.write(self.style.SUCCESS('✅ Запись выполнена'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Ошибка записи: {e}'))

        # Тест 2: Чтение из кеша
        self.stdout.write('2. Чтение из кеша...')
        try:
            value = cache.get('test_key')
            self.stdout.write(self.style.SUCCESS(f'✅ Получено: {value}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Ошибка чтения: {e}'))

        # Тест 3: Проверка существования
        self.stdout.write('3. Проверка существования...')
        try:
            if cache.has_key('test_key'):
                self.stdout.write(self.style.SUCCESS('✅ Ключ существует'))
            else:
                self.stdout.write(self.style.WARNING('⚠️ Ключ не найден'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Ошибка: {e}'))

        # Тест 4: Удаление
        self.stdout.write('4. Удаление из кеша...')
        try:
            cache.delete('test_key')
            self.stdout.write(self.style.SUCCESS('✅ Удаление выполнено'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Ошибка удаления: {e}'))

        self.stdout.write(self.style.SUCCESS('\n✅ Тестирование завершено!'))
