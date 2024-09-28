from common.tasks import custom_mail_admins
from django.utils.log import AdminEmailHandler


class CustomAdminEmailHandler(AdminEmailHandler):
    def send_mail(self, subject, message, *args, **kwargs) -> None:
        temp_kwargs = kwargs
        temp_kwargs["connection"] = self.connection()
        custom_mail_admins(subject, message, *args, **temp_kwargs)
