#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from dotenv import load_dotenv


def main():
    """Run administrative tasks."""
    # Load environment variables from .env file (prioritize specific env files)
    env_file = None
    if os.path.exists('.env.development'):
        env_file = '.env.development'
    elif os.path.exists('.env.production'):
        env_file = '.env.production'
    elif os.path.exists('.env'):
        env_file = '.env'
    
    if env_file:
        load_dotenv(env_file)
    
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'my_api_project.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
