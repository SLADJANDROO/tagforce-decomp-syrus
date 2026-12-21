#include "tf1_ownership_guard.h"
.set noreorder
.set noat
.text
.align 2
.extern g_tf1_eboot_inventory_base
.extern g_tf1_custom_card_states
.extern g_tf1_custom_card_state_count
/* MIPS native inventory resolver. Preserve original vanilla implementation
 * for every ID not registered by the plugin. Each custom row is 8 bytes:
 * external card ID (word), status record (word), initialized before hook.
 * Do not call C/malloc from the engine's state initializer. */
.globl tf1_ownership_guard_hook
.ent tf1_ownership_guard_hook
tf1_ownership_guard_hook:
    addiu $sp, $sp, -0x10
    sw $t0, 0x00($sp)
    sw $t1, 0x04($sp)
    sw $v1, 0x08($sp)
    sll $v0, $a0, 16
    srl $v0, $v0, 16
    lui $t1, %hi(g_tf1_custom_card_state_count)
    lw $t1, %lo(g_tf1_custom_card_state_count)($t1)
    beqz $t1, 2f
    nop
    lui $t0, %hi(g_tf1_custom_card_states)
    addiu $t0, $t0, %lo(g_tf1_custom_card_states)
1:
    lw $v1, 0x00($t0)
    beq $v0, $v1, 3f
    nop
    addiu $t0, $t0, 8
    addiu $t1, $t1, -1
    bnez $t1, 1b
    nop
2:
    lw $v1, 0x08($sp)
    lw $t0, 0x00($sp)
    lw $t1, 0x04($sp)
    addiu $sp, $sp, 0x10
    /* The original function begins at +0x39E3C; patched first 8 bytes
     * are a stack frame and a return address save. Resume at +0x39E44. */
    addiu $sp, $sp, -0x10
    sw $ra, 0x0c($sp)
    sw $v1, 0x00($sp)
    lui $v0, %hi(g_tf1_eboot_inventory_base)
    lw $v0, %lo(g_tf1_eboot_inventory_base)($v0)
    lui $v1, 0x0003
    ori $v1, $v1, 0x9e44
    addu $v0, $v0, $v1
    lw $v1, 0x00($sp)
    jr $v0
    nop
3:
    addiu $v0, $t0, 4
    lw $v1, 0x08($sp)
    lw $t0, 0x00($sp)
    lw $t1, 0x04($sp)
    addiu $sp, $sp, 0x10
    jr $ra
    nop
.end tf1_ownership_guard_hook
