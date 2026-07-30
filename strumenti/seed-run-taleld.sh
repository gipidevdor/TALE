#!/usr/bin/env bash
# SPDX-License-Identifier: BSD-3-Clause
#
# seed-run-taleld.sh — smoke C3d: VM seedbc + taleld.seedbc → golden Mach-O pre;
# poi firma ad hoc + run → exit 42.
#
# NON è taleld ospite (PNT-0005): esegue solo la VM macchina (C3b) sul seedbc
# abbassato (C2b), confronta bit vs golden, riusa prova-exit42-run per lo stadio
# firma→run. NON attiva TOOLCHAIN_READY.
#
# Contratto path VM (allineato a PNT-0007 «path fisso»; C3b documenta in LEGGIMI):
#   ingresso seedbc: /tmp/tale-seed-vm.seedbc
#   uscita halt:     /tmp/tale-seed-vm.out
#   binario VM:      src/bootstrap/nucleo/seed-vm.macho.pre.bin
#
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"

SEED_VM_PRE="${SEED_VM_PRE:-$REPO/src/bootstrap/nucleo/seed-vm.macho.pre.bin}"
SEEDBC="${SEEDBC:-$REPO/src/seed/taleld.seedbc.bin}"
GOLDEN="${GOLDEN:-$REPO/docs/normativa/vettori/exit42.macho.pre.bin}"
VM_IN="${SEED_VM_IN:-/tmp/tale-seed-vm.seedbc}"
VM_OUT="${SEED_VM_OUT:-/tmp/tale-seed-vm.out}"
VM_RUN="${SEED_VM_RUN:-$REPO/build/seed-vm-run}"
EXIT42_RUN="${EXIT42_RUN:-$REPO/build/seed-run-taleld}"

echo "seed-run-taleld — smoke VM + taleld.seedbc (NON taleld ospite; PNT-0005)"

arch="$(uname -m 2>/dev/null || true)"
os="$(uname -s 2>/dev/null || true)"
if [[ "$os" != "Darwin" ]] || [[ "$arch" != "arm64" && "$arch" != "aarch64" ]]; then
  echo "SKIP seed-run-taleld: richiede macOS Darwin arm64 (os=$os arch=$arch)"
  echo "CI: usare if: runner.os == 'macOS' && runner.arch == 'ARM64'"
  exit 0
fi

if [[ ! -f "$SEEDBC" ]]; then
  echo "FAIL: manca seedbc taleld: $SEEDBC" >&2
  exit 1
fi

if [[ ! -f "$GOLDEN" ]]; then
  echo "FAIL: manca golden Mach-O pre: $GOLDEN" >&2
  exit 1
fi

if [[ ! -f "$SEED_VM_PRE" ]]; then
  echo "FAIL: manca VM seedbc: $SEED_VM_PRE" >&2
  echo "Atteso da C3b (seed-vm.macho.pre.bin). Contratto path:" >&2
  echo "  copia seedbc → $VM_IN" >&2
  echo "  VM scrive halt → $VM_OUT" >&2
  echo "  poi: cmp $VM_OUT vs golden; firma+run → exit 42" >&2
  exit 1
fi

mkdir -p "$(dirname "$VM_RUN")" "$(dirname "$EXIT42_RUN")"
rm -f "$VM_OUT"
cp "$SEEDBC" "$VM_IN"
cp "$SEED_VM_PRE" "$VM_RUN"
chmod +x "$VM_RUN"

echo "→ firma ad hoc VM: $VM_RUN"
codesign -s - --force "$VM_RUN"

echo "→ esegue VM (seedbc=$VM_IN → out=$VM_OUT)"
if ! "$VM_RUN"; then
  rc=$?
  echo "FAIL: seed-vm uscito con $rc" >&2
  exit 1
fi

if [[ ! -f "$VM_OUT" ]]; then
  echo "FAIL: VM non ha prodotto $VM_OUT (halt buffer non persistito)" >&2
  exit 1
fi

echo "→ cmp vs golden exit42.macho.pre.bin"
if ! cmp -s "$VM_OUT" "$GOLDEN"; then
  echo "FAIL: uscita VM ≠ golden Mach-O pre-firma" >&2
  echo "  out:    $VM_OUT ($(wc -c <"$VM_OUT") byte)" >&2
  echo "  golden: $GOLDEN ($(wc -c <"$GOLDEN") byte)" >&2
  exit 1
fi
echo "OK  Mach-O pre-firma bit-identico al golden ($(wc -c <"$GOLDEN") byte)"

echo "→ firma ad hoc + run → exit 42"
python3 "$REPO/strumenti/prova-exit42-run.py" \
  --macho "$VM_OUT" \
  --out "$EXIT42_RUN"

echo "seed-run-taleld OK"
