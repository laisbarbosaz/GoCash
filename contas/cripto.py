import hashlib
import hmac

from cryptography.fernet import Fernet, MultiFernet
from django.conf import settings


def normalizar(email):
    return (email or '').strip().lower()


def _fernet():
    chaves = [chave.strip() for chave in settings.EMAIL_CHAVE.split(',') if chave.strip()]
    return MultiFernet([Fernet(chave) for chave in chaves])


def cifrar(email):
    return _fernet().encrypt(normalizar(email).encode()).decode()


def decifrar(texto):
    if not texto:
        return ''
    return _fernet().decrypt(texto.encode()).decode()


def impressao(email):
    return hmac.new(settings.EMAIL_CHAVE_BUSCA.encode(), normalizar(email).encode(), hashlib.sha256).hexdigest()
