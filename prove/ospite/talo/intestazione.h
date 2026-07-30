#ifndef TALE_TALO_INTESTAZIONE_H
#define TALE_TALO_INTESTAZIONE_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

#define TALE_TALO_MAGIA_0 0x54u /* T */
#define TALE_TALO_MAGIA_1 0x41u /* A */
#define TALE_TALO_MAGIA_2 0x4Cu /* L */
#define TALE_TALO_MAGIA_3 0x4Fu /* O */
#define TALE_TALO_VERSIONE_FORMATO 1u
#define TALE_TALO_ARCH_AARCH64 1u
#define TALE_TALO_LE 1u
#define TALE_TALO_INTESTAZIONE_SIZE 32u

typedef struct {
    uint16_t versione_formato;
    uint16_t architettura;
    uint16_t ordine_byte;
    uint16_t conteggio_sezioni;
    uint64_t dimensione_file;
    uint64_t impronta;
} tale_talo_intestazione;

/* Valida magia/versione/arch/endian e legge i campi. Non verifica CRC in Fase 1 minima. */
bool tale_talo_legge_intestazione(const uint8_t *buf, size_t len, tale_talo_intestazione *out);

/* Scrive un’intestazione minima (impronta = 0). */
bool tale_talo_scrive_intestazione(uint8_t *buf, size_t len, const tale_talo_intestazione *in);

#endif
