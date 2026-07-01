"""
bob_baseline.py — Wireshark Baseline Test
Used together with alice_baseline.py.
Receives the plaintext message and prints it to the screen.
"""

import socket

BOB_HOST = "127.0.0.1"
BOB_PORT = 9004


def main():
    print("=" * 55)
    print(" BOB BASELINE — Plaintext Transmission Receiver")
    print("=" * 55)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((BOB_HOST, BOB_PORT))
    server.listen(1)
    print(f"[BASELINE] Listening... {BOB_HOST}:{BOB_PORT}")

    conn, addr = server.accept()
    data = conn.recv(4096)
    print(f"[BASELINE] Plaintext received: '{data.decode()}'")
    conn.close()


if __name__ == "__main__":
    main()
