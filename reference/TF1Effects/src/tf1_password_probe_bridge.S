#include "tf1_password_probe.h"
.set noreorder
.set noat
.text
.align 2
.extern g_tf1_eboot_password_base
.extern tf1_password_probe_route
/* EBOOT:475E8 entry; a0 = decimal password; v0 = Card ID or -1.
 * Replay overwritten prologue exactly for all vanilla passwords. */
.globl tf1_password_search_hook
.ent tf1_password_search_hook
tf1_password_search_hook:
    addiu $sp, $sp, -0x70
    sw $ra, 0x00($sp)
    sw $a0, 0x04($sp)
    sw $a1, 0x08($sp)
    sw $a2, 0x0c($sp)
    sw $a3, 0x10($sp)
    sw $v1, 0x14($sp)
    sw $t0, 0x18($sp)
    sw $t1, 0x1c($sp)
    sw $t9, 0x20($sp)
    sw $t2, 0x24($sp)
    sw $t3, 0x28($sp)
    sw $t4, 0x2c($sp)
    sw $t5, 0x30($sp)
    sw $t6, 0x34($sp)
    sw $t7, 0x38($sp)
    sw $t8, 0x3c($sp)
    mfhi $t0
    sw $t0, 0x40($sp)
    mflo $t0
    sw $t0, 0x44($sp)
    jal tf1_password_probe_route
    nop
    addiu $t0, $zero, -1
    beq $v0, $t0, tf1_password_vanilla
    nop
    /* Matched: return a valid existing ID in donor-probe mode. */
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0c($sp)
    lw $a3, 0x10($sp)
    lw $v1, 0x14($sp)
    lw $t0, 0x18($sp)
    lw $t1, 0x1c($sp)
    lw $t9, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2c($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3c($sp)
    lw $t0, 0x40($sp)
    mthi $t0
    lw $t0, 0x44($sp)
    mtlo $t0
    lw $t0, 0x18($sp)
    jr $ra
    addiu $sp, $sp, 0x70

tf1_password_vanilla:
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0c($sp)
    lw $a3, 0x10($sp)
    lw $v1, 0x14($sp)
    lw $t0, 0x18($sp)
    lw $t1, 0x1c($sp)
    lw $t9, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2c($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3c($sp)
    lw $t0, 0x40($sp)
    mthi $t0
    lw $t0, 0x44($sp)
    mtlo $t0
    lw $t0, 0x18($sp)
    addiu $sp, $sp, 0x70
    /* EBOOT original prologue from 0x475E8. */
    addiu $sp, $sp, -0x10
    sw $ra, 0x0c($sp)
    /* v0 is overwritten by the original search logic. */
    lui $v0, %hi(g_tf1_eboot_password_base)
    lw $v0, %lo(g_tf1_eboot_password_base)($v0)
    lui $v1, 0x0004
    ori $v1, $v1, 0x75F0
    addu $v0, $v0, $v1
    jr $v0
    nop
.end tf1_password_search_hook
