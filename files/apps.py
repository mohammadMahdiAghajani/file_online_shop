from django.apps import AppConfig


class FilesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'files'
    verbose_name = 'فایل‌ها'

    def ready(self):
        from django.db.utils import OperationalError, ProgrammingError

        from .models import Category, DEFAULT_CATEGORY_CHOICES

        try:
            for slug, name in DEFAULT_CATEGORY_CHOICES:
                Category.objects.get_or_create(slug=slug, defaults={'name': name})
        except (OperationalError, ProgrammingError):
            # پایگاه داده هنوز آماده نیست (مثلاً قبل از اجرای مایگریشن‌ها)
            return

