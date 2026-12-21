#include "tf1_image_probe.h"

.set noreorder
.set noat
.text
.align 2

.extern g_tf1_eboot_image_base
.extern tf1_image_probe_id

/* Signature: a0=context, a1=card_id, a2=request_flags.
 * Do not change the context or any argument except a1 when swap-test opt-in.
 * Preserve even caller-saved t registers: TF1 uses nonstandard live ranges.
 */
.globl tf1_image_request_hook
.ent tf1_image_request_hook
tf1_image_request_hook:
    addiu $sp, $sp, -0x80
    sw $ra, 0x00($sp)
    sw $a0, 0x04($sp)
    sw $a1, 0x08($sp)
    sw $a2, 0x0c($sp)
    sw $a3, 0x10($sp)
    sw $v0, 0x14($sp)
    sw $v1, 0x18($sp)
    sw $t0, 0x1c($sp)
    sw $t1, 0x20($sp)
    sw $t2, 0x24($sp)
    sw $t3, 0x28($sp)
    sw $t4, 0x2c($sp)
    sw $t5, 0x30($sp)
    sw $t6, 0x34($sp)
    sw $t7, 0x38($sp)
    sw $t8, 0x3c($sp)
    sw $t9, 0x40($sp)
    mfhi $t0
    sw $t0, 0x44($sp)
    mflo $t0
    sw $t0, 0x48($sp)
    move $a0, $a1
    addiu $a1, $zero, 1
    jal tf1_image_probe_id
    nop
    sw $v0, 0x08($sp)
    b tf1_image_probe_resume_request
    nop
.end tf1_image_request_hook

/* Signature: a0=output, a1=context, a2=card_id, a3=entry_count;
 * an additional stack argument may also be live. Never touch it.
 */
.globl tf1_image_result_hook
.ent tf1_image_result_hook
tf1_image_result_hook:
    addiu $sp, $sp, -0x80
    sw $ra, 0x00($sp)
    sw $a0, 0x04($sp)
    sw $a1, 0x08($sp)
    sw $a2, 0x0c($sp)
    sw $a3, 0x10($sp)
    sw $v0, 0x14($sp)
    sw $v1, 0x18($sp)
    sw $t0, 0x1c($sp)
    sw $t1, 0x20($sp)
    sw $t2, 0x24($sp)
    sw $t3, 0x28($sp)
    sw $t4, 0x2c($sp)
    sw $t5, 0x30($sp)
    sw $t6, 0x34($sp)
    sw $t7, 0x38($sp)
    sw $t8, 0x3c($sp)
    sw $t9, 0x40($sp)
    mfhi $t0
    sw $t0, 0x44($sp)
    mflo $t0
    sw $t0, 0x48($sp)
    move $a0, $a2
    addiu $a1, $zero, 2
    jal tf1_image_probe_id
    nop
    sw $v0, 0x0c($sp)
    b tf1_image_probe_resume_result
    nop
.end tf1_image_result_hook

/* Both probe functions need to resume exactly after the overwritten 8 bytes.
 * $v0 is free to hold the jump address: it is not a live inbound argument in
 * the original EBOOT prologues, and the native body overwrites it itself.
 */
tf1_image_probe_resume_request:
    lw $t0, 0x44($sp)
    mthi $t0
    lw $t0, 0x48($sp)
    mtlo $t0
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0c($sp)
    lw $a3, 0x10($sp)
    lw $v1, 0x18($sp)
    lw $t0, 0x1c($sp)
    lw $t1, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2c($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3c($sp)
    lw $t9, 0x40($sp)
    lw $v0, 0x14($sp)
    addiu $sp, $sp, 0x80
    /* Replay original first two instructions. */
    addiu $sp, $sp, -0x20
    sw $ra, 0x1c($sp)
    lui $v0, %hi(g_tf1_eboot_image_base)
    lw $v0, %lo(g_tf1_eboot_image_base)($v0)
    lui $v1, 0x0004
    ori $v1, $v1, 0xDB84
    addu $v0, $v0, $v1
    jr $v0
    nop

tf1_image_probe_resume_result:
    lw $t0, 0x44($sp)
    mthi $t0
    lw $t0, 0x48($sp)
    mtlo $t0
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0c($sp)
    lw $a3, 0x10($sp)
    lw $v1, 0x18($sp)
    lw $t0, 0x1c($sp)
    lw $t1, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2c($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3c($sp)
    lw $t9, 0x40($sp)
    lw $v0, 0x14($sp)
    addiu $sp, $sp, 0x80
    addiu $sp, $sp, -0x20
    sw $ra, 0x1c($sp)
    lui $v0, %hi(g_tf1_eboot_image_base)
    lw $v0, %lo(g_tf1_eboot_image_base)($v0)
    lui $v1, 0x0004
    ori $v1, $v1, 0xDD2C
    addu $v0, $v0, $v1
    jr $v0
    nop
