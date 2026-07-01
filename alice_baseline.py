"""
alice_baseline.py — Wireshark Baseline Test
Sends the message in plaintext (unencrypted).
Used to show in Wireshark that the message is readable in the clear.
"""

import socket

BOB_HOST = "127.0.0.1"
BOB_PORT = 9004   # Separate port for the baseline

M = "Network Security Homework"


def main():
    print("=" * 55)
    print(" ALICE BASELINE — Plaintext Transmission (Wireshark Test)")
    print("=" * 55)
    print(f"[BASELINE] Plaintext message: '{M}'")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((BOB_HOST, BOB_PORT))
    sock.sendall(M.encode("utf-8"))
    sock.close()
    print(f"[BASELINE→BOB] Message sent in plaintext. Should be visible in Wireshark.")


if __name__ == "__main__":
    main()
