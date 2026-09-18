#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
#
# verifica-seed-lower-taleld-strutturato — F2b-11:
# abbassa-taleld-strutturato@seed-vm ≡ taleld-strutturato.seedbc.bin.
# Fixture Seed (non lower algoritmico completo); ≠ bump C2 taleld flattened.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SEED_VM_PRE="$REPO/src/bootstrap/nucleo/seed-vm.macho.pre.bin"
SEEDBC_ABBASSA="$REPO/src/seed/abbassa-taleld-strutturato.seedbc.bin"
GOLDEN="$REPO/src/seed/taleld-strutturato.seedbc.bin"
VM_IN="${SEED_VM_IN:-/tmp/tale-seed-vm.seedbc}"
VM_OUT="${SEED_VM_OUT:-/tmp/tale-seed-vm.out}"
VM_RUN="$REPO/build/seed-vm-abbassa-taleld-strutturato-run"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64|Darwin-aarch64) ;;
  *) echo "FAIL: richiede macOS Darwin arm64 (ora $(uname -s) $(uname -m))" >&2; exit 1 ;;
esac
echo "verifica-seed-lower-taleld-strutturato — fixture su seed-vm (F2b-11)"
test -f "$SEEDBC_ABBASSA" || {
  echo "FAIL: manca $SEEDBC_ABBASSA — python3 strumenti/seed-emit-strutturato.py --abbassa-taleld-strutturato --write" >&2
  exit 1
}
test -f "$SEED_VM_PRE" || { echo "FAIL: manca $SEED_VM_PRE" >&2; exit 1; }
test -f "$GOLDEN" || { echo "FAIL: manca $GOLDEN" >&2; exit 1; }
mkdir -p "$(dirname "$VM_RUN")"
cp "$SEED_VM_PRE" "$VM_RUN"
chmod +x "$VM_RUN"
codesign -s - --force "$VM_RUN" >/dev/null 2>&1
rm -f "$VM_OUT"
cp "$SEEDBC_ABBASSA" "$VM_IN"
echo "→ seed-vm: $SEEDBC_ABBASSA → $VM_OUT (taleld-strutturato)"
"$VM_RUN" || { echo "FAIL: seed-vm uscito ≠ 0" >&2; exit 1; }
test -f "$VM_OUT" || { echo "FAIL: VM non ha scritto $VM_OUT" >&2; exit 1; }
cmp -s "$VM_OUT" "$GOLDEN" || {
  echo "FAIL: uscita ≠ taleld-strutturato.seedbc.bin (TALE-E-SEEDLOW-0011)" >&2
  exit 1
}
echo "OK  abbassa-taleld-strutturato@seed-vm: $VM_OUT ≡ taleld-strutturato.seedbc.bin"
echo "verifica-seed-lower-taleld-strutturato OK"
