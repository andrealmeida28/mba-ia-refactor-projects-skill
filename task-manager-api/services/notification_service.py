import logging
import smtplib
from email.message import EmailMessage

log = logging.getLogger(__name__)


class NotificationService:
    """Envia notificações por e-mail. Sem SMTP configurado, apenas registra que não enviou."""

    def __init__(self, host='', port=587, user='', password='', sender=''):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.sender = sender or user

    @classmethod
    def from_config(cls, config):
        return cls(
            host=config.get('SMTP_HOST', ''),
            port=config.get('SMTP_PORT', 587),
            user=config.get('SMTP_USER', ''),
            password=config.get('SMTP_PASSWORD', ''),
            sender=config.get('SMTP_SENDER', ''),
        )

    @property
    def enabled(self):
        return bool(self.host and self.user and self.password)

    def send_email(self, to, subject, body):
        if not self.enabled:
            log.debug('SMTP não configurado; notificação "%s" não enviada', subject)
            return False
        message = EmailMessage()
        message['Subject'] = subject
        message['From'] = self.sender
        message['To'] = to
        message.set_content(body)
        try:
            with smtplib.SMTP(self.host, self.port, timeout=10) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(message)
        except (smtplib.SMTPException, OSError):
            log.exception('Falha ao enviar notificação "%s"', subject)
            return False
        log.info('Notificação "%s" enviada', subject)
        return True

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
                f"Prioridade: {task.priority}\nStatus: {task.status}")
        return self.send_email(user.email, subject, body)

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        return self.send_email(user.email, subject, body)
