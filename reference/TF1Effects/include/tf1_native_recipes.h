#ifndef TF1_NATIVE_RECIPES_H
#define TF1_NATIVE_RECIPES_H
#include <stdint.h>
/* Optional modduel_eng RAM-only extension, not a replacement for the base game.
 * Must be called only after the module was found and TOML registry frozen.
 * Returns 0 for no recipes or success; negative means NO patch was retained.
 */
int tf1_native_recipes_install(uint32_t duel_base, uint32_t image_bytes);
void tf1_native_recipes_forget(void); /* module has already unloaded */
#endif
