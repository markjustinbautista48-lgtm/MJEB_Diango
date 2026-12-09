"""
ASGI config for Student_Information_Systemt project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Student_Information_Systemt.settings")

application = get_asgi_application()
