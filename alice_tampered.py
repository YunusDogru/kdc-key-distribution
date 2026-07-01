"""
alice_tampered.py — Integrity Test
Flips one bit of H(M) → triggers "Verification Failed" on Bob.
Identical to alice.py, except one bit of the hash is corrupted before enc_msg is sent.
"""

import socket
import hashlib

from crypto_utils import (
    aes_encrypt, aes_decrypt, sha256_hash,
    send_msg, recv_msg
)

KDC_HOST = "127.0.0.1"
KDC_PORT = 9001
BOB_HOST = "127.0.0.1"
BOB_PORT = 9003

IDA    = "ALICE"
IDB    = "BOB"
M      = "Network Security Homework"
KA_KDC = hashlib.sha256(b"alice_master_secret").digest()


def flip_first_bit(data: bytes) -> bytes:
    """Flips the most significant bit of the first byte (XOR 0x80)."""
    return bytes([data[0] ^ 0x80]) + data[1:]


def main():
    print("=" * 55)
    print(" ALICE (TAMPERED) — Integrity Test Mode")
    print(" ⚠️  One bit of H(M) will be flipped!")
    print("=" * 55)

    # Obtain KS from the KDC (normal flow)
    kdc_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    kdc_sock.connect((KDC_HOST, KDC_PORT))
    send_msg(kdc_sock, f"{IDA},{IDB}".encode())
    enc_ks_alice = recv_msg(kdc_sock)
    enc_ticket   = recv_msg(kdc_sock)
    kdc_sock.close()

    KS = aes_decrypt(KA_KDC, enc_ks_alice)
    print(f"[ALICE] KS obtained: {KS.hex()}")

    # Connect to Bob
    bob_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    bob_sock.connect((BOB_HOST, BOB_PORT))
    send_msg(bob_sock, enc_ticket)
    print(f"[ALICE→BOB] Ticket forwarded.")

    # Build M || H(M)
    M_bytes = M.encode("utf-8")
    H_M     = sha256_hash(M_bytes)
    print(f"\n[ALICE] H(M) original : {H_M.hex()}")

    # ── 1 BIT FLIP ───────────────────────────────────────────────────────────
    H_M_tampered = flip_first_bit(H_M)
    print(f"[ALICE] H(M) tampered : {H_M_tampered.hex()}  ← 1 bit flip!")

    M_HM_tampered = M_bytes + H_M_tampered   # Concatenate with the corrupted hash
    enc_msg       = aes_encrypt(KS, M_HM_tampered)
    print(f"[ALICE] E(KS, M||H_tampered): {enc_msg.hex()}")

    send_msg(bob_sock, enc_msg)
    print(f"\n[ALICE→BOB] Tampered message sent → expecting 'Verification Failed' on Bob.")
    bob_sock.close()


if __name__ == "__main__":
    main()
