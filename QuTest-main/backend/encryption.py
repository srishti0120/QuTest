"""
encryption.py
AES-256-CBC encryption / decryption helpers using PyCryptodome.
"""

import json
import base64

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes


def encrypt(data: dict | list | str, key: bytes) -> dict:
    """
    Encrypt arbitrary Python data (dict / list / str) with AES-256-CBC.

    Returns a JSON-serialisable dict containing:
      - ciphertext  : base64-encoded encrypted bytes
      - iv          : base64-encoded initialisation vector
    """
    plaintext = json.dumps(data).encode("utf-8")
    iv = get_random_bytes(16)                        # fresh IV every call
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))

    return {
        "ciphertext": base64.b64encode(ciphertext).decode("utf-8"),
        "iv": base64.b64encode(iv).decode("utf-8"),
    }


def decrypt(payload: dict, key: bytes) -> dict | list | str:
    """
    Decrypt a payload produced by `encrypt()`.

    `payload` must contain 'ciphertext' and 'iv' (both base64-encoded strings).
    Returns the original Python object.
    """
    ciphertext = base64.b64decode(payload["ciphertext"])
    iv = base64.b64decode(payload["iv"])
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plaintext = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return json.loads(plaintext.decode("utf-8"))
