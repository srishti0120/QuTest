"""
crypto/encryption.py
AES-256-CBC encrypt / decrypt helpers (PyCryptodome).
"""

from __future__ import annotations
import base64
import json

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad


def encrypt(data: dict | list | str, key: bytes) -> dict:
    """
    Encrypt any JSON-serialisable object.

    Returns {"ciphertext": <b64>, "iv": <b64>}
    """
    plaintext = json.dumps(data).encode("utf-8")
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ct = cipher.encrypt(pad(plaintext, AES.block_size))
    return {
        "ciphertext": base64.b64encode(ct).decode(),
        "iv":         base64.b64encode(iv).decode(),
    }


def decrypt(payload: dict, key: bytes) -> dict | list | str:
    """Inverse of `encrypt`."""
    ct = base64.b64decode(payload["ciphertext"])
    iv = base64.b64decode(payload["iv"])
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plain = unpad(cipher.decrypt(ct), AES.block_size)
    return json.loads(plain.decode("utf-8"))
