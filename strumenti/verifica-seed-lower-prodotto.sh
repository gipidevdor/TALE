#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
#
# verifica-seed-lower-prodotto — Onda E4/E5: abbassa su seed-vm ≡ golden taleas.
# Cammino primario: abbassa.seedbc.bin strutturato --(seed-vm)--> ≡ taleas.seedbc.bin
# Hex E2 deprecato: make verifica-seed-lower-hex-e2
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SEED_VM_PRE="$REPO/src/bootstrap/nucleo/seed-vm.macho.pre.bin"
SEEDBC_ABBASSA="$REPO/src/seed/abbassa.seedbc.bin"
GOLDEN_TALEAS="$REPO/src/seed/taleas.seedbc.bin"
VM_IN="${SEED_VM_IN:-/tmp/tale-seed-vm.seedbc}"
VM_OUT="${SEED_VM_OUT:-/tmp/tale-seed-vm.out}"
VM_RUN="$REPO/build/seed-vm-abbassa-run"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64|Darwin-aarch64) ;;
  *) echo "FAIL: richiede macOS Darwin arm64 (ora $(uname -s) $(uname -m))" >&2; exit 1 ;;
esac
echo "verifica-seed-lower-prodotto — abbassa su seed-vm (E4/E5; ≠ hex E2; ≠ oracolo D)"
test -f "$SEEDBC_ABBASSA" || { echo "FAIL: manca $SEEDBC_ABBASSA — python3 strumenti/seed-emit-strutturato.py --write" >&2; exit 1; }
test -f "$SEED_VM_PRE" || { echo "FAIL: manca $SEED_VM_PRE" >&2; exit 1; }
test -f "$GOLDEN_TALEAS" || { echo "FAIL: manca $GOLDEN_TALEAS" >&2; exit 1; }
mkdir -p "$(dirname "$VM_RUN")"
rm -f "$VM_OUT"
cp "$SEEDBC_ABBASSA" "$VM_IN"
cp "$SEED_VM_PRE" "$VM_RUN"
chmod +x "$VM_RUN"
codesign -s - --force "$VM_RUN" >/dev/null 2>&1
echo "→ seed-vm: $SEEDBC_ABBASSA → $VM_OUT"
"$VM_RUN" || { echo "FAIL: seed-vm uscito ≠ 0" >&2; exit 1; }
test -f "$VM_OUT" || { echo "FAIL: VM non ha scritto $VM_OUT" >&2; exit 1; }
cmp -s "$VM_OUT" "$GOLDEN_TALEAS" || { echo "FAIL: uscita ≠ taleas.seedbc.bin (TALE-E-SEEDLOW-0007)" >&2; exit 1; }
echo "OK  abbassa@seed-vm: $VM_OUT ≡ taleas.seedbc.bin"
echo "verifica-seed-lower-prodotto OK (cammino VM/abbassa; hex E2 = make verifica-seed-lower-hex-e2)"
