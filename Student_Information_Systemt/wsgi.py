"""
WSGI config for Student_Information_Systemt project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Student_Information_Systemt.settings")

application = get_wsgi_application()
