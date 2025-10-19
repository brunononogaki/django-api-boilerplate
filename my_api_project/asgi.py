"""
ASGI config for my_api_project project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os
from dotenv import load_dotenv

from django.core.asgi import get_asgi_application

# Load environment variables from .env file (prioritize specific env files)
env_file = None
if os.path.exists('.env.production'):
    env_file = '.env.production'
elif os.path.exists('.env.development'):
    env_file = '.env.development'
elif os.path.exists('.env'):
    env_file = '.env'

if env_file:
    load_dotenv(env_file)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'my_api_project.settings')

application = get_asgi_application()
