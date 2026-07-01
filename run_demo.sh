#!/usr/bin/env bash
#
# run_demo.sh — One-shot demo/test runner for the KDC key-distribution project.
#
# Starts the KDC and Bob in the background, runs Alice (normal flow) and then
# alice_tampered (integrity test), and prints all output in a single terminal.
# Everything is cleaned up automatically on exit.
#
# Usage:  ./run_demo.sh
#
set -u

# Pick a Python interpreter: prefer a local ./venv, else python3.
if [ -x "./venv/bin/python" ]; then
    PY="./venv/bin/python"
else
    PY="python3"
fi

# -u = unbuffered output so the background server logs appear in real time.
PYRUN="$PY -u"

LOGDIR="$(mktemp -d)"
KDC_LOG="$LOGDIR/kdc.log"
BOB_LOG="$LOGDIR/bob.log"

cleanup() {
    kill "${KDC_PID:-}" "${BOB_PID:-}" 2>/dev/null
    rm -rf "$LOGDIR"
}
trap cleanup EXIT

echo "==================================================================="
echo " KDC Key-Distribution Demo — starting servers (KDC + Bob)"
echo "==================================================================="

$PYRUN kdc.py > "$KDC_LOG" 2>&1 &
KDC_PID=$!
$PYRUN bob.py > "$BOB_LOG" 2>&1 &
BOB_PID=$!

# Suppress the shell's "Terminated" job-control message when we kill them on exit.
disown "$KDC_PID" "$BOB_PID" 2>/dev/null || true

# Give the servers a moment to bind their ports.
sleep 1.5

echo
echo "########  SCENARIO 1: Normal flow (expect: Verification Successful)  ########"
echo
$PYRUN alice.py
sleep 1

echo
echo "########  SCENARIO 2: Tampered message (expect: Verification Failed)  ########"
echo
$PYRUN alice_tampered.py
sleep 1

echo
echo "===================================================================="
echo " KDC LOG (server side)"
echo "===================================================================="
cat "$KDC_LOG"

echo
echo "===================================================================="
echo " BOB LOG (server side — verification results are here)"
echo "===================================================================="
cat "$BOB_LOG"

echo
echo "===================================================================="
echo " Demo finished. Verification results (from Bob):"
echo "===================================================================="
grep -E "Verification (Successful|Failed)" "$BOB_LOG"
