/* SPDX-License-Identifier: BSD-3-Clause */
#ifndef TALE_TALO_TALO_H
#define TALE_TALO_TALO_H

#include <stddef.h>
#include <stdint.h>

/* Validazione minima intestazione TALO v1 (PNT-0002). */

#define TALE_TALO_MAGIA_0 0x54u /* 'T' */
#define TALE_TALO_MAGIA_1 0x41u /* 'A' */
#define TALE_TALO_MAGIA_2 0x4Cu /* 'L' */
#define TALE_TALO_MAGIA_3 0x4Fu /* 'O' */
#define TALE_TALO_HEADER_SIZE 32u
#define TALE_TALO_VERSIONE 1u
#define TALE_TALO_ARCH_AARCH64 1u
#define TALE_TALO_LE 1u

enum {
    TALE_TALO_OK = 0,
    TALE_TALO_E_MAGIA = 1,      /* TALE-E-TALO-0001 */
    TALE_TALO_E_VERSIONE = 2,   /* TALE-E-TALO-0002 */
    TALE_TALO_E_LIMITI = 3,     /* TALE-E-TALO-0003 */
    TALE_TALO_E_ARCH = 4
};

typedef struct {
    uint16_t versione_formato;
    uint16_t architettura;
    uint16_t ordine_byte;
    uint16_t conteggio_sezioni;
    uint32_t riservato;
    uint64_t dimensione_file;
    uint64_t impronta;
} tale_talo_header;

int tale_talo_header_leggi(const uint8_t *buf, size_t len, tale_talo_header *out);
int tale_talo_header_valida(const tale_talo_header *h, size_t len_file);
int tale_talo_header_scrivi(uint8_t *buf, size_t len, const tale_talo_header *h);

#endif /* TALE_TALO_TALO_H */
