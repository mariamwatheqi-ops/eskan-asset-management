# I imported Fernet from the cryptography library to encrypt and decrypt data
from cryptography.fernet import Fernet

# I imported os to read the Fernet key from the environment
import os


# This function gets the Fernet encryption object using my key from .env
def get_fernet():

    # I read the key from the environment
    key = os.environ.get("FERNET_KEY", "")

    # I return a Fernet object that can encrypt and decrypt
    return Fernet(key.encode()) if key else None


# This function encrypts a text value before storing it in the database
def encrypt_value(value):

    # I get my Fernet object
    f = get_fernet()

    # If there is no key, I return the value as-is
    if not f or not value:
        return value

    # I encrypt the value and return it as a string
    return f.encrypt(value.encode()).decode()


# This function decrypts a value retrieved from the database
def decrypt_value(value):

    # I get my Fernet object
    f = get_fernet()

    # If there is no key, I return the value as-is
    if not f or not value:
        return value

    # I try to decrypt — if it fails I return the value unchanged
    try:
        return f.decrypt(value.encode()).decode()
    except Exception:
        return value
