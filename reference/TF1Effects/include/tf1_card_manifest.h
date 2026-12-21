#ifndef TF1_CARD_MANIFEST_H
#define TF1_CARD_MANIFEST_H
#include <stddef.h>
#include <stdint.h>
/* 5G10.53 opt-in: the sole authored card ID is card.toml:id.
 * Paths are presentation names, never identifiers. Vanilla-effect manifests
 * do not create card database records or replace original artwork. */
#define TF1_MANIFEST_MAX 48u
#define TF1_MANIFEST_MAX_BYTES 8192u
#define TF1_MANIFEST_ROOT "ms0:/PSP/PLUGINS/TF1Effects/cards"
typedef struct Tf1Manifest {
    uint16_t id;
    uint8_t vanilla_effect;
    char dirname[64];
} Tf1Manifest;
int tf1_manifest_scan_once(const char *root);
unsigned tf1_manifest_count(void);
const Tf1Manifest *tf1_manifest_at(unsigned i);
const Tf1Manifest *tf1_manifest_find(uint16_t id);
int tf1_manifest_is_vanilla_effect(uint16_t id);
const char *tf1_manifest_dirname(uint16_t id);
int tf1_manifest_path(char *out,size_t cap,const char *root,uint16_t id,const char *filename);
int tf1_manifest_read(const char *path,char *buf,size_t cap);
unsigned tf1_manifest_errors(void);
#ifdef TF1_HOST_TEST
void tf1_manifest_test_reset(void);
#endif
#endif
