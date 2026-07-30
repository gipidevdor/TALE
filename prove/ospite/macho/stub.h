#ifndef TALE_MACHO_STUB_H
#define TALE_MACHO_STUB_H

#include <stdint.h>
#include <stdbool.h>

/* Stub Fase 1 — preparazione verso PNT-0004. */

#define TALE_MH_MAGIC_64 0xFEEDFACFu
#define TALE_CPU_TYPE_ARM64 0x0100000Cu
#define TALE_MH_EXECUTE 0x2u

typedef struct {
    uint32_t magic;
    uint32_t cputype;
    uint32_t filetype;
} tale_macho_minimo;

bool tale_macho_intestazione_minima(tale_macho_minimo *out);

#endif
