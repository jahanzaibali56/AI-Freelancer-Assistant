import os

from db import init_db

bind = f"0.0.0.0:{os.getenv('PORT', '5000')}"


def on_starting(server):
    init_db()
