from django.core.mail import send_mail
from django.core.cache import cache
from django.utils import timezone
from django.conf import settings
import logging
from .models import Mailing, MailingAttempt, Client

logger = logging.getLogger(__name__)


class MailingService:
    """Сервис для работы с рассылками"""

    @staticmethod
    def send_mailing(mailing_id: int):
        """Отправка рассылки"""
        try:
            mailing = Mailing.objects.get(id=mailing_id)
        except Mailing.DoesNotExist:
            return False, 'Рассылка не найдена'

        if not mailing.can_send():
            return False, 'Рассылка не может быть отправлена'

        recipients = mailing.recipients.all()
        if not recipients.exists():
            return False, 'Нет получателей для рассылки'

        success_count = 0
        failed_count = 0
        attempts = []

        for client in recipients:
            try:
                result = send_mail(
                    subject=mailing.message.subject,
                    message=mailing.message.body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[client.email],
                    fail_silently=False,
                )

                status = MailingAttempt.Status.SUCCESS if result else MailingAttempt.Status.FAILED
                response = 'Письмо отправлено успешно' if result else 'Ошибка отправки'

                if result:
                    success_count += 1
                else:
                    failed_count += 1

                attempts.append(MailingAttempt(
                    mailing=mailing,
                    client=client,
                    status=status,
                    server_response=response
                ))

            except Exception as e:
                failed_count += 1
                attempts.append(MailingAttempt(
                    mailing=mailing,
                    client=client,
                    status=MailingAttempt.Status.FAILED,
                    server_response=str(e)
                ))
                logger.error(f'Ошибка отправки для {client.email}: {e}')

        if attempts:
            MailingAttempt.objects.bulk_create(attempts)

        # Кеширование статистики
        MailingService.cache_mailing_stats(mailing_id, success_count, failed_count)
        mailing.update_status()

        return True, f'Отправлено: {success_count}, Ошибок: {failed_count}'

    @staticmethod
    def get_mailing_stats(mailing_id: int):
        """Получение статистики с кешированием"""
        cache_key = f'mailing_stats_{mailing_id}'
        stats = cache.get(cache_key)

        if stats is None:
            attempts = MailingAttempt.objects.filter(mailing_id=mailing_id)
            stats = {
                'total': attempts.count(),
                'success': attempts.filter(status=MailingAttempt.Status.SUCCESS).count(),
                'failed': attempts.filter(status=MailingAttempt.Status.FAILED).count(),
            }
            cache.set(cache_key, stats, timeout=3600)

        return stats

    @staticmethod
    def cache_mailing_stats(mailing_id: int, success_count: int, failed_count: int):
        cache_key = f'mailing_stats_{mailing_id}'
        stats = {'total': success_count + failed_count, 'success': success_count, 'failed': failed_count}
        cache.set(cache_key, stats, timeout=3600)

    @staticmethod
    def clear_mailing_cache(mailing_id: int):
        cache.delete(f'mailing_stats_{mailing_id}')
