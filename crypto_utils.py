"""
crypto_utils.py — Shared Cryptography Helpers
AES-256-CBC encryption/decryption and SHA-256 hash functions.
"""

import os
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding as sym_padding
from cryptography.hazmat.backends import default_backend

HASH_SIZE  = 32   # SHA-256 → 32 bytes
KEY_SIZE   = 32   # AES-256 → 32-byte key
BLOCK_SIZE = 16   # AES block size (CBC IV)


def aes_encrypt(key: bytes, plaintext: bytes) -> bytes:
    """
    Encrypt with AES-256-CBC.
    Returns: IV (16 bytes) + Ciphertext
    """
    if len(key) != KEY_SIZE:
        raise ValueError(f"Key must be 32 bytes, got: {len(key)}")
    iv      = os.urandom(BLOCK_SIZE)
    padder  = sym_padding.PKCS7(128).padder()
    padded  = padder.update(plaintext) + padder.finalize()
    cipher  = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    enc     = cipher.encryptor()
    ct      = enc.update(padded) + enc.finalize()
    return iv + ct


def aes_decrypt(key: bytes, data: bytes) -> bytes:
    """
    Decrypt with AES-256-CBC.
    Takes: IV (16 bytes) + Ciphertext
    """
    if len(key) != KEY_SIZE:
        raise ValueError(f"Key must be 32 bytes, got: {len(key)}")
    iv       = data[:BLOCK_SIZE]
    ct       = data[BLOCK_SIZE:]
    cipher   = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec      = cipher.decryptor()
    padded   = dec.update(ct) + dec.finalize()
    unpadder = sym_padding.PKCS7(128).unpadder()
    return unpadder.update(padded) + unpadder.finalize()


def sha256_hash(data: bytes) -> bytes:
    """Compute a SHA-256 hash. Returns 32 bytes."""
    return hashlib.sha256(data).digest()


# ─── Socket protocol helpers (used by all entities)
import struct

def send_msg(sock, data: bytes) -> None:
    """Send a 4-byte big-endian length header + data."""
    sock.sendall(struct.pack(">I", len(data)) + data)


def recv_msg(sock) -> bytes:
    """Read the 4-byte header and receive the full message."""
    header = _recv_exact(sock, 4)
    length = struct.unpack(">I", header)[0]
    return _recv_exact(sock, length)


def _recv_exact(sock, n: int) -> bytes:
    """Block until exactly n bytes have been received."""
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("Connection closed unexpectedly")
        buf += chunk
    return buf
