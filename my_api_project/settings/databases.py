import os
from .environment import BASE_DIR
from utils.environment import get_env_variable

# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

# Get database engine from environment, default to PostgreSQL
DATABASE_ENGINE = get_env_variable('DATABASE_ENGINE', 'django.db.backends.postgresql')

# Configure database based on engine
if DATABASE_ENGINE == 'django.db.backends.sqlite3':
    # SQLite configuration
    DATABASES = {
        'default': {
            'ENGINE': DATABASE_ENGINE,
            'NAME': BASE_DIR / get_env_variable('DATABASE_NAME', 'db.sqlite3'),
        }
    }
else:
    # PostgreSQL configuration (default)
    DATABASES = {
        'default': {
            'ENGINE': DATABASE_ENGINE,
            'NAME': get_env_variable('DB_NAME'),
            'USER': get_env_variable('DB_USER'),
            'PASSWORD': get_env_variable('DB_PASSWORD'),
            'HOST': get_env_variable('DB_HOST', 'localhost'),
            'PORT': get_env_variable('DB_PORT', '5432'),
            'OPTIONS': {
                'connect_timeout': 60,
            }
        }
    }

# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]