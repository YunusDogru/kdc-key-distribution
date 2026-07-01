# Network Security Homework

A simulation of **KDC-based symmetric key distribution** (a Needham–Schroeder-style
protocol) implemented with TCP sockets in Python. Alice obtains a session key from a
Key Distribution Center (KDC), forwards a ticket to Bob, and sends an
integrity-protected message. The project also includes an integrity-tampering test
and a plaintext baseline for Wireshark analysis.

## Protocol Overview

```
                 request(IDA, IDB)
   Alice  ───────────────────────────────►  KDC
   Alice  ◄───  E(KA_KDC, KS)  +  E(KB_KDC, KS‖IDA)  ───  KDC

   Alice  ───  E(KB_KDC, KS‖IDA)  (ticket)  ──────────►  Bob
   Alice  ───  E(KS, M ‖ H(M))               ──────────►  Bob
                                       Bob verifies H(M)
```

- **KA_KDC / KB_KDC** — pre-shared master keys (Alice↔KDC, Bob↔KDC), derived as
  `SHA-256("alice_master_secret")` and `SHA-256("bob_master_secret")`.
- **KS** — random 256-bit session key generated per request by the KDC.
- **Confidentiality** — AES-256-CBC (random IV per message).
- **Integrity** — the message is sent as `M ‖ H(M)` with `H = SHA-256`; Bob
  recomputes the hash and compares.

## Files

| File | Role |
|------|------|
| `crypto_utils.py`     | Shared crypto helpers: AES-256-CBC, SHA-256, length-prefixed socket protocol |
| `kdc.py`              | Key Distribution Center — generates KS and distributes it (port 9001) |
| `alice.py`            | Sender — gets KS, forwards the ticket, sends `E(KS, M‖H(M))` |
| `bob.py`              | Receiver — decrypts the ticket and message, verifies integrity (port 9003) |
| `alice_tampered.py`   | Integrity test — flips one bit of `H(M)` to trigger "Verification Failed" |
| `alice_baseline.py`   | Plaintext sender for a Wireshark baseline capture (port 9004) |
| `bob_baseline.py`     | Plaintext receiver for the baseline capture (port 9004) |
| `run_demo.sh`         | One-command demo (Linux/macOS): runs the normal + tampered scenarios and prints all output |
| `run_demo.bat`        | One-command demo (Windows): same as `run_demo.sh` |

## Requirements

- Python 3.8+
- [`cryptography`](https://pypi.org/project/cryptography/) (see `requirements.txt`)

### Setup

```bash
# create and activate a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# install dependencies
pip install -r requirements.txt
```

## Quick Test (one command)

The easiest way to test the project is the bundled demo runner. It starts the KDC and
Bob in the background, runs `alice.py` (normal flow) and then `alice_tampered.py`
(integrity test), prints the KDC and Bob logs in **one terminal**, and cleans up the
background servers automatically. Two equivalent scripts are provided — pick the one
for your OS:

### Linux / macOS — `run_demo.sh`

```bash
chmod +x run_demo.sh   # first time only, make it executable
./run_demo.sh
```

### Windows — `run_demo.bat`

```bat
REM from a cmd / PowerShell window in the project folder:
run_demo.bat
```

Or simply **double-click `run_demo.bat`** in File Explorer.

### Expected result

Both scripts finish by summarizing the two verification outcomes:

```
[BOB] ✅ Verification Successful!    <- normal flow
[BOB] ❌ Verification Failed!        <- tampered flow
```

> **Interpreter:** each script uses a local virtual environment if one exists
> (`./venv/bin/python` on Linux/macOS, `venv\Scripts\python.exe` on Windows), and
> otherwise falls back to the system Python (`python3` / `python`). Make sure the
> `cryptography` dependency is installed first (see [Setup](#setup)).

For a step-by-step walkthrough (and to watch traffic in Wireshark), run each
component manually as described below.

## Usage

Each component runs in its own terminal. Start the servers (KDC and Bob) first, then
run Alice. **The verification result appears in Bob's terminal** (`✅ Verification
Successful!` / `❌ Verification Failed!`).

### 1. Normal flow (successful verification)

```bash
# Terminal 1 — start the KDC
python kdc.py

# Terminal 2 — start Bob
python bob.py

# Terminal 3 — run Alice
python alice.py
```

Expected result on Bob: `✅ Verification Successful!`

### 2. Integrity test (tampered message)

With `kdc.py` and `bob.py` still running:

```bash
# Terminal 3 — run the tampered Alice
python alice_tampered.py
```

Expected result on Bob: `❌ Verification Failed!` (one bit of `H(M)` was flipped).

### 3. Plaintext baseline (Wireshark)

Demonstrates that, without encryption, the message is readable on the wire.

```bash
# Terminal 1 — start the plaintext receiver
python bob_baseline.py

# Terminal 2 — send the plaintext message
python alice_baseline.py
```

Capture loopback traffic on port **9004** in Wireshark to see the message in the clear,
then compare against the encrypted flow on ports 9001/9003.

## Ports

| Port | Used by |
|------|---------|
| 9001 | KDC |
| 9003 | Bob (encrypted flow) |
| 9004 | Bob baseline (plaintext flow) |

## Notes

- This is an educational simulation. The protocol has no timestamps/nonces, so it does
  not defend against replay attacks; integrity is provided by `H(M)` inside the
  encrypted payload rather than a dedicated MAC. Production systems should use
  authenticated encryption (e.g. AES-GCM or HMAC) and freshness guarantees.
