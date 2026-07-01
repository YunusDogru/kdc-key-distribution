"""
bob.py — Bob (Receiver)
Port : 9003
Role : Receives the ticket and encrypted message from Alice, then verifies them.

Workflow:
  1. Receive E(KB, KS||IDA) from Alice → D(KB, ...) → obtain KS and IDA
  2. Receive E(KS, M||H(M)) from Alice → D(KS, ...) → obtain M and H(M)
  3. Compute H(M), compare with the received value → Verification OK / Failed
"""

import socket
import hashlib

from crypto_utils import (
    aes_decrypt, sha256_hash,
    send_msg, recv_msg
)

# ─── Constants
BOB_HOST  = "127.0.0.1"
BOB_PORT  = 9003
HASH_SIZE = 32   # SHA-256 → 32 bytes

# Pre-shared master key: Bob ↔ KDC
KB_KDC = hashlib.sha256(b"bob_master_secret").digest()


# ─── Alice handler
def handle_alice(conn: socket.socket, addr):
    print(f"\n{'='*55}")
    print(f"[BOB] Alice connected: {addr}")

    try:
        # ── Step 1: receive the ticket → D(KB, KS||IDA)
        enc_ticket = recv_msg(conn)
        print(f"\n[BOB] E(KB, KS||IDA) received : {enc_ticket.hex()}")

        ks_ida = aes_decrypt(KB_KDC, enc_ticket)
        KS     = ks_ida[:32]            # First 32 bytes = KS
        IDA    = ks_ida[32:].decode()   # Remaining bytes = IDA (string)

        print(f"[BOB] D(KB_KDC, ...) decrypted:")
        print(f"[BOB]   KS  : {KS.hex()}")
        print(f"[BOB]   IDA : '{IDA}'")

        # ── Step 2: receive the encrypted message → D(KS, M||H(M))
        enc_msg = recv_msg(conn)
        print(f"\n[BOB] E(KS, M||H(M)) received : {enc_msg.hex()}")

        M_HM         = aes_decrypt(KS, enc_msg)
        received_H_M = M_HM[-HASH_SIZE:]        # Last 32 bytes = H(M)
        M_bytes      = M_HM[:-HASH_SIZE]        # The rest      = M
        M            = M_bytes.decode("utf-8")

        print(f"[BOB] D(KS, ...) decrypted:")
        print(f"[BOB]   M (received)      : '{M}'")
        print(f"[BOB]   H(M) (received)   : {received_H_M.hex()}")

        # ── Step 3: integrity verification
        calculated_H_M = sha256_hash(M_bytes)
        print(f"[BOB]   H(M) (computed)   : {calculated_H_M.hex()}")

        print(f"\n{'─'*55}")
        if calculated_H_M == received_H_M:
            print("[BOB] ✅ Verification Successful!")
            print(f"[BOB] Message verified: '{M}'")
        else:
            print("[BOB] ❌ Verification Failed!")
            print("[BOB] Message integrity broken — data was tampered with!")

    except Exception as e:
        print(f"[BOB] ERROR: {e}")
    finally:
        conn.close()
        print(f"{'='*55}")


# ─── Main server
def main():
    print("=" * 55)
    print(" BOB — Receiver")
    print("=" * 55)
    print(f"[BOB] Host     : {BOB_HOST}:{BOB_PORT}")
    print(f"[BOB] KB_KDC   : {KB_KDC.hex()}")
    print("=" * 55)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((BOB_HOST, BOB_PORT))
    server.listen(5)
    print(f"[BOB] Listening... ({BOB_HOST}:{BOB_PORT})\n")

    while True:
        conn, addr = server.accept()
        handle_alice(conn, addr)


if __name__ == "__main__":
    main()
