"""Ponto de entrada para servidores WSGI (PythonAnywhere, gunicorn, etc.)."""
from app import app as application  # noqa: F401
