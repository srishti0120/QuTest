import os

# -------------------------------
# Project Structure
# -------------------------------
folders = [
    "q-exam/backend"
]

files_content = {

    # Quantum Key Generator
    "q-exam/backend/quantum_key.py": '''
from qiskit import QuantumCircuit, Aer, execute

def generate_quantum_bits(n=128):
    qc = QuantumCircuit(n, n)

    for i in range(n):
        qc.h(i)

    qc.measure(range(n), range(n))

    simulator = Aer.get_backend('qasm_simulator')
    result = execute(qc, simulator, shots=1).result()

    bits = list(result.get_counts().keys())[0]
    return bits
''',

    # Encryption Module
    "q-exam/backend/encryption.py": '''
import hashlib
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

def generate_aes_key(quantum_bits):
    return hashlib.sha256(quantum_bits.encode()).digest()

def encrypt_message(message, key):
    cipher = AES.new(key, AES.MODE_ECB)
    return cipher.encrypt(pad(message.encode(), 16))

def decrypt_message(ciphertext, key):
    cipher = AES.new(key, AES.MODE_ECB)
    return unpad(cipher.decrypt(ciphertext), 16).decode()
''',

    # Main FastAPI App
    "q-exam/backend/main.py": '''
from fastapi import FastAPI
from quantum_key import generate_quantum_bits
from encryption import generate_aes_key, encrypt_message, decrypt_message

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Quantum Exam Portal Running 🚀"}

@app.get("/start_exam")
def start_exam():
    bits = generate_quantum_bits(128)
    aes_key = generate_aes_key(bits)

    question = "What is Artificial Intelligence?"
    encrypted = encrypt_message(question, aes_key)

    return {
        "quantum_bits": bits,
        "encrypted_question": encrypted.hex()
    }

@app.get("/test_decrypt")
def test_decrypt():
    bits = generate_quantum_bits(128)
    key = generate_aes_key(bits)

    message = "Quantum Exam Test"
    encrypted = encrypt_message(message, key)
    decrypted = decrypt_message(encrypted, key)

    return {
        "original": message,
        "decrypted": decrypted
    }
'''
}

# -------------------------------
# Create Folders
# -------------------------------
for folder in folders:
    os.makedirs(folder, exist_ok=True)

# -------------------------------
# Create Files with UTF-8 Encoding
# -------------------------------
for file_path, content in files_content.items():
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content.strip())

print("Project created successfully!")