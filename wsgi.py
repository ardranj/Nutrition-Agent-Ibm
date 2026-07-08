"""
wsgi.py — Production entry point for Gunicorn / uWSGI
Usage: gunicorn wsgi:app --bind 0.0.0.0:8000 --workers 2 --timeout 120
"""
from app import app

if __name__ == "__main__":
    app.run()
