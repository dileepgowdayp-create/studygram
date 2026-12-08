"""
WSGI entry point for production hosting (PythonAnywhere, Gunicorn, Waitress).

Exposes the Flask application object as `application` (standard WSGI name)
and `app`.
"""

import os
import sys

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.app import create_app

application = create_app()
app = application
