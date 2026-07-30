#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Giacomo Picchiarelli
# SPDX-License-Identifier: BSD-3-Clause
#
# verifica-seed-lower-hex-e2 — smoke INTERMEDIO Onda E2 (nuclei hex canone).
# Deprecato come path primario: usare make verifica-seed-lower-prodotto (VM/abbassa).
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
NUCLEO="$REPO/src/bootstrap/nucleo"
BUILD="$REPO/build"
mkdir -p "$BUILD"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64|Darwin-aarch64) ;;
  *)
    echo "FAIL: verifica-seed-lower-hex-e2 richiede macOS Darwin arm64 (ora $(uname -s) $(uname -m))" >&2
    exit 1
    ;;
esac
run_one() {
  local name="$1"
  local pre="$2"
  local out="$3"
  local golden="$4"
  local run="$BUILD/${name}-run"
  if [[ ! -f "$pre" ]]; then echo "FAIL: manca $pre" >&2; exit 1; fi
  if [[ ! -f "$golden" ]]; then echo "FAIL: manca $golden" >&2; exit 1; fi
  cp "$pre" "$run"
  chmod +x "$run"
  codesign -s - --force "$run" >/dev/null 2>&1
  rm -f "$out"
  "$run"
  if [[ ! -f "$out" ]]; then echo "FAIL: $name non ha scritto $out" >&2; exit 1; fi
  if ! cmp -s "$out" "$golden"; then
    echo "FAIL: $name uscita ≠ $(basename "$golden") (TALE-E-SEEDLOW-0007)" >&2
    exit 1
  fi
  echo "OK  $name: $out ≡ $(basename "$golden")"
}
echo "verifica-seed-lower-hex-e2 — nucleo/hex E2 INTERMEDIO (deprecato come path primario)"
run_one seed-lower-taleas "$NUCLEO/seed-lower-taleas.macho.pre.bin" /tmp/tale-seed-lower.seedbc "$REPO/src/seed/taleas.seedbc.bin"
run_one seed-lower-taleld "$NUCLEO/seed-lower-taleld.macho.pre.bin" /tmp/tale-seed-lower-taleld.seedbc "$REPO/src/seed/taleld.seedbc.bin"
echo "verifica-seed-lower-hex-e2 OK (preferire make verifica-seed-lower-prodotto)"
