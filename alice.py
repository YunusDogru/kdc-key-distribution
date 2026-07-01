"""
alice.py — Alice (Sender)
Role : Obtains a session key from the KDC and sends an encrypted message to Bob.

Workflow:
  1. Send request(IDA, IDB) to the KDC
  2. Receive E(KA_KDC, KS) and E(KB, KS||IDA) from the KDC
  3. D(KA_KDC, ...) → obtain KS
  4. Forward the ticket to Bob: E(KB, KS||IDA)
  5. Send the message to Bob: E(KS, M || H(M))
"""

import socket
import hashlib

from crypto_utils import (
    aes_encrypt, aes_decrypt, sha256_hash,
    send_msg, recv_msg
)

# ─── Constants
KDC_HOST = "127.0.0.1"
KDC_PORT = 9001

BOB_HOST = "127.0.0.1"
BOB_PORT = 9003

IDA = "ALICE"
IDB = "BOB"
M   = "Network Security Homework"   # Message to send

# Pre-shared master key: Alice ↔ KDC
KA_KDC = hashlib.sha256(b"alice_master_secret").digest()


# ─── Main Alice logic
def main():
    print("=" * 55)
    print(" ALICE — Sender")
    print("=" * 55)
    print(f"[ALICE] IDA       : {IDA}")
    print(f"[ALICE] IDB       : {IDB}")
    print(f"[ALICE] Message M : {M}")
    print(f"[ALICE] KA_KDC    : {KA_KDC.hex()}")

    # ── Step 1: connect to the KDC, send the request
    print(f"\n{'─'*55}")
    print("[ALICE] Connecting to KDC...")
    kdc_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    kdc_sock.connect((KDC_HOST, KDC_PORT))

    request = f"{IDA},{IDB}"
    send_msg(kdc_sock, request.encode())
    print(f"[ALICE→KDC] request('{IDA}', '{IDB}') sent.")

    # ── Step 2: receive the two encrypted packets from the KDC
    enc_ks_alice = recv_msg(kdc_sock)   # E(KA_KDC, KS)
    enc_ticket   = recv_msg(kdc_sock)   # E(KB, KS||IDA)
    kdc_sock.close()

    print(f"[KDC→ALICE] E(KA_KDC, KS)   received: {enc_ks_alice.hex()}")
    print(f"[KDC→ALICE] E(KB, KS||IDA)  received: {enc_ticket.hex()}")

    # ── Step 3: D(KA_KDC, ...) → obtain KS
    KS = aes_decrypt(KA_KDC, enc_ks_alice)
    print(f"\n[ALICE] D(KA_KDC, E(KA_KDC,KS)) → KS: {KS.hex()}")

    # ── Step 4: connect to Bob, forward the ticket
    print(f"\n{'─'*55}")
    print("[ALICE] Connecting to Bob...")
    bob_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    bob_sock.connect((BOB_HOST, BOB_PORT))

    send_msg(bob_sock, enc_ticket)
    print(f"[ALICE→BOB] E(KB, KS||IDA) forwarded : {enc_ticket.hex()}")

    # ── Step 5: build M || H(M), encrypt, send
    M_bytes  = M.encode("utf-8")
    H_M      = sha256_hash(M_bytes)           # H(M) — 32 bytes
    M_HM     = M_bytes + H_M                  # M || H(M)
    enc_msg  = aes_encrypt(KS, M_HM)          # E(KS, M||H(M))

    print(f"\n[ALICE] M              : {M}")
    print(f"[ALICE] M (hex)        : {M_bytes.hex()}")
    print(f"[ALICE] H(M)           : {H_M.hex()}")
    print(f"[ALICE] M||H(M) length : {len(M_HM)} bytes")
    print(f"[ALICE] E(KS,M||H(M))  : {enc_msg.hex()}")

    send_msg(bob_sock, enc_msg)
    print(f"\n[ALICE→BOB] E(KS, M||H(M)) sent.")
    bob_sock.close()

    print(f"\n{'='*55}")
    print("[ALICE] Done.")


if __name__ == "__main__":
    main()
