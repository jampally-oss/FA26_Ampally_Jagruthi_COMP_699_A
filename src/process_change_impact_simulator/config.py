import os, secrets
from pathlib import Path
class Config:
    ROOT=Path(__file__).resolve().parent
    DATABASE_PATH=os.environ.get('DATABASE_PATH',str(ROOT/'instance'/'process_simulator.db'))
    SECRET_KEY=os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    SESSION_COOKIE_HTTPONLY=True
    SESSION_COOKIE_SAMESITE='Lax'
    SESSION_COOKIE_SECURE=os.environ.get('HTTPS_ONLY')=='1'
    MAX_CONTENT_LENGTH=2*1024*1024
