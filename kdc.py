"""
kdc.py — Key Distribution Center
Port : 9001
Role : On Alice's request, generates a session key (KS) and distributes it.

Workflow:
  1. Receive request(IDA, IDB) from Alice
  2. Generate a random KS
  3. Send Alice → E(KA_KDC, KS)
  4. Send Alice → E(KB_KDC, KS || IDA)  [ticket to be forwarded to Bob]
"""

import socket
import os
import hashlib

from crypto_utils import aes_encrypt, send_msg, recv_msg

# ─── Network settings
KDC_HOST = "127.0.0.1"
KDC_PORT = 9001

# ─── Master keys (pre-shared, fixed)
# In a real system these keys would be shared over secure channels.
KA_KDC = hashlib.sha256(b"alice_master_secret").digest()  # Alice ↔ KDC
KB_KDC = hashlib.sha256(b"bob_master_secret").digest()    # Bob   ↔ KDC


# ─── Client handler
def handle_client(conn: socket.socket, addr):
    print(f"\n{'='*55}")
    print(f"[KDC] New connection: {addr}")

    try:
        # ── Step 1: receive request(IDA, IDB)
        request = recv_msg(conn).decode()
        IDA, IDB = [x.strip() for x in request.split(",")]
        print(f"[KDC] Request received → IDA='{IDA}', IDB='{IDB}'")

        # ── Step 2: generate a random session key
        KS = os.urandom(32)  # 256-bit random session key
        print(f"\n[KDC] KS generated  : {KS.hex()}")

        # ── Step 3: E(KA_KDC, KS) — for Alice
        enc_ks_alice = aes_encrypt(KA_KDC, KS)
        print(f"[KDC] E(KA_KDC, KS) : {enc_ks_alice.hex()}")

        # ── Step 4: E(KB_KDC, KS || IDA) — ticket for Bob
        ticket_plain  = KS + IDA.encode()          # KS (32 bytes) + IDA (string)
        enc_ticket    = aes_encrypt(KB_KDC, ticket_plain)
        print(f"[KDC] Ticket content: KS({len(KS)}B) || IDA('{IDA}')")
        print(f"[KDC] E(KB, KS||IDA): {enc_ticket.hex()}")

        # ── Step 5: send both packets to Alice
        send_msg(conn, enc_ks_alice)
        send_msg(conn, enc_ticket)
        print(f"\n[KDC] → Sent to Alice: E(KA_KDC,KS) + E(KB,KS||IDA)")

    except Exception as e:
        print(f"[KDC] ERROR: {e}")
    finally:
        conn.close()


# ─── Main server
def main():
    print("=" * 55)
    print(" KDC — Key Distribution Center")
    print("=" * 55)
    print(f"[KDC] Host     : {KDC_HOST}:{KDC_PORT}")
    print(f"[KDC] KA_KDC   : {KA_KDC.hex()}")
    print(f"[KDC] KB_KDC   : {KB_KDC.hex()}")
    print("=" * 55)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((KDC_HOST, KDC_PORT))
    server.listen(5)
    print(f"[KDC] Listening... ({KDC_HOST}:{KDC_PORT})")

    while True:
        conn, addr = server.accept()
        handle_client(conn, addr)


if __name__ == "__main__":
    main()
