"""
WSGI config for file_shop project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

from file_shop.startup import ensure_database_schema

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'file_shop.settings')

ensure_database_schema()
application = get_wsgi_application()

