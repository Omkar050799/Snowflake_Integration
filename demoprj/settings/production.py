from ..base import *

SECRET_KEY = '@=&uxk$gj-pi_wbj2^@+kgvq3h=x^yrftea5%03e+)@bhbydry'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = ['*']

# Database settings for app
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'demo',
        'HOST': '127.0.0.1',
        'PORT': '5432',
        'USER': 'omkar',
        'PASSWORD': 'Reset@123'
    }
}
