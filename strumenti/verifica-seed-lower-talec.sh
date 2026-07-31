#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
#
# verifica-seed-lower-talec — F2b-7: abbassa-talec@seed-vm ≡ talec.seedbc.bin.
# Fixture Seed (non lower algoritmico completo); ≠ bump C2 taleas/taleld.
# Se l’emit supera FILE_CAP (64 KiB), skip VM (PNT-0024 §5.8; host obbligatorio).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SEED_VM_PRE="$REPO/src/bootstrap/nucleo/seed-vm.macho.pre.bin"
SEEDBC_ABBASSA="$REPO/src/seed/abbassa-talec.seedbc.bin"
GOLDEN_TALEC="$REPO/src/seed/talec.seedbc.bin"
VM_IN="${SEED_VM_IN:-/tmp/tale-seed-vm.seedbc}"
VM_OUT="${SEED_VM_OUT:-/tmp/tale-seed-vm.out}"
VM_RUN="$REPO/build/seed-vm-abbassa-talec-run"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64|Darwin-aarch64) ;;
  *) echo "FAIL: richiede macOS Darwin arm64 (ora $(uname -s) $(uname -m))" >&2; exit 1 ;;
esac
echo "verifica-seed-lower-talec — abbassa-talec su seed-vm (F2b-7)"
test -f "$GOLDEN_TALEC" || { echo "FAIL: manca $GOLDEN_TALEC" >&2; exit 1; }
EMIT_SIZE="$(
  REPO="$REPO" python3 - <<'PY'
import importlib.util, sys, os
from pathlib import Path
ROOT = Path(os.environ["REPO"]).resolve()
spec = importlib.util.spec_from_file_location(
    "emit", ROOT / "strumenti" / "seed-emit-strutturato.py"
)
mod = importlib.util.module_from_spec(spec)
sys.modules["emit"] = mod
spec.loader.exec_module(mod)
print(len(mod.emit_abbassa_talec(write=False, verbose=False)))
PY
)"
if [ "$EMIT_SIZE" -gt 65536 ]; then
  echo "OK  SKIP abbassa-talec@seed-vm (emit ${EMIT_SIZE} B > FILE_CAP; host AbbassaFixtureTalec)"
  echo "verifica-seed-lower-talec OK (skip FILE_CAP)"
  exit 0
fi
test -f "$SEEDBC_ABBASSA" || {
  echo "FAIL: manca $SEEDBC_ABBASSA — python3 strumenti/seed-emit-strutturato.py --abbassa-talec --write" >&2
  exit 1
}
test -f "$SEED_VM_PRE" || { echo "FAIL: manca $SEED_VM_PRE" >&2; exit 1; }
mkdir -p "$(dirname "$VM_RUN")"
cp "$SEED_VM_PRE" "$VM_RUN"
chmod +x "$VM_RUN"
codesign -s - --force "$VM_RUN" >/dev/null 2>&1
rm -f "$VM_OUT"
cp "$SEEDBC_ABBASSA" "$VM_IN"
echo "→ seed-vm: $SEEDBC_ABBASSA → $VM_OUT (talec)"
"$VM_RUN" || { echo "FAIL: seed-vm uscito ≠ 0" >&2; exit 1; }
test -f "$VM_OUT" || { echo "FAIL: VM non ha scritto $VM_OUT" >&2; exit 1; }
cmp -s "$VM_OUT" "$GOLDEN_TALEC" || {
  echo "FAIL: uscita ≠ talec.seedbc.bin (TALE-E-SEEDLOW-0007)" >&2
  exit 1
}
echo "OK  abbassa-talec@seed-vm: $VM_OUT ≡ talec.seedbc.bin"
echo "verifica-seed-lower-talec OK"
