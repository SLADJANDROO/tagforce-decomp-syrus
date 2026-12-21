/* 5G10.3: five all-callsite JAL tail wrappers. Original callee runs
 * with unchanged SP, GP, registers and RA. Original JAL delay slot executes.
 * No return-value tracing: intercepting return would require changing RA or
 * the native stack discipline, which is intentionally avoided. */
.set noreorder
.set noat
.text
.align 2
.extern tf1_fobs_record
.extern g_tf1_fobs_target_1
.globl tf1_fobs_wrapper_1
.ent tf1_fobs_wrapper_1
tf1_fobs_wrapper_1:
    addiu $sp, $sp, -0x90
    sw $ra, 0x00($sp)
    sw $a0, 0x04($sp)
    sw $a1, 0x08($sp)
    sw $a2, 0x0C($sp)
    sw $a3, 0x10($sp)
    sw $v0, 0x14($sp)
    sw $v1, 0x18($sp)
    sw $t0, 0x1C($sp)
    sw $t1, 0x20($sp)
    sw $t2, 0x24($sp)
    sw $t3, 0x28($sp)
    sw $t4, 0x2C($sp)
    sw $t5, 0x30($sp)
    sw $t6, 0x34($sp)
    sw $t7, 0x38($sp)
    sw $t8, 0x3C($sp)
    sw $t9, 0x40($sp)
    sw $gp, 0x44($sp)
    mfhi $t0
    sw $t0, 0x48($sp)
    mflo $t0
    sw $t0, 0x4C($sp)
    sw $s0, 0x50($sp)
    sw $s1, 0x54($sp)
    sw $s2, 0x58($sp)
    sw $s3, 0x5C($sp)
    sw $s4, 0x60($sp)
    sw $s5, 0x64($sp)
    sw $s6, 0x68($sp)
    sw $s7, 0x6C($sp)
    addiu $a0, $zero, 1
    move $a1, $sp
    jal tf1_fobs_record
    nop
    lw $t0, 0x48($sp)
    mthi $t0
    lw $t0, 0x4C($sp)
    mtlo $t0
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0C($sp)
    lw $a3, 0x10($sp)
    lw $v0, 0x14($sp)
    lw $v1, 0x18($sp)
    lw $t0, 0x1C($sp)
    lw $t1, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2C($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3C($sp)
    lw $t9, 0x40($sp)
    lw $gp, 0x44($sp)
    addiu $sp, $sp, 0x90
    lui $at, %hi(g_tf1_fobs_target_1)
    lw $at, %lo(g_tf1_fobs_target_1)($at)
    jr $at
    nop
.end tf1_fobs_wrapper_1

.extern g_tf1_fobs_target_2
.globl tf1_fobs_wrapper_2
.ent tf1_fobs_wrapper_2
tf1_fobs_wrapper_2:
    addiu $sp, $sp, -0x90
    sw $ra, 0x00($sp)
    sw $a0, 0x04($sp)
    sw $a1, 0x08($sp)
    sw $a2, 0x0C($sp)
    sw $a3, 0x10($sp)
    sw $v0, 0x14($sp)
    sw $v1, 0x18($sp)
    sw $t0, 0x1C($sp)
    sw $t1, 0x20($sp)
    sw $t2, 0x24($sp)
    sw $t3, 0x28($sp)
    sw $t4, 0x2C($sp)
    sw $t5, 0x30($sp)
    sw $t6, 0x34($sp)
    sw $t7, 0x38($sp)
    sw $t8, 0x3C($sp)
    sw $t9, 0x40($sp)
    sw $gp, 0x44($sp)
    mfhi $t0
    sw $t0, 0x48($sp)
    mflo $t0
    sw $t0, 0x4C($sp)
    sw $s0, 0x50($sp)
    sw $s1, 0x54($sp)
    sw $s2, 0x58($sp)
    sw $s3, 0x5C($sp)
    sw $s4, 0x60($sp)
    sw $s5, 0x64($sp)
    sw $s6, 0x68($sp)
    sw $s7, 0x6C($sp)
    addiu $a0, $zero, 2
    move $a1, $sp
    jal tf1_fobs_record
    nop
    lw $t0, 0x48($sp)
    mthi $t0
    lw $t0, 0x4C($sp)
    mtlo $t0
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0C($sp)
    lw $a3, 0x10($sp)
    lw $v0, 0x14($sp)
    lw $v1, 0x18($sp)
    lw $t0, 0x1C($sp)
    lw $t1, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2C($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3C($sp)
    lw $t9, 0x40($sp)
    lw $gp, 0x44($sp)
    addiu $sp, $sp, 0x90
    lui $at, %hi(g_tf1_fobs_target_2)
    lw $at, %lo(g_tf1_fobs_target_2)($at)
    jr $at
    nop
.end tf1_fobs_wrapper_2

.extern g_tf1_fobs_target_3
.globl tf1_fobs_wrapper_3
.ent tf1_fobs_wrapper_3
tf1_fobs_wrapper_3:
    addiu $sp, $sp, -0x90
    sw $ra, 0x00($sp)
    sw $a0, 0x04($sp)
    sw $a1, 0x08($sp)
    sw $a2, 0x0C($sp)
    sw $a3, 0x10($sp)
    sw $v0, 0x14($sp)
    sw $v1, 0x18($sp)
    sw $t0, 0x1C($sp)
    sw $t1, 0x20($sp)
    sw $t2, 0x24($sp)
    sw $t3, 0x28($sp)
    sw $t4, 0x2C($sp)
    sw $t5, 0x30($sp)
    sw $t6, 0x34($sp)
    sw $t7, 0x38($sp)
    sw $t8, 0x3C($sp)
    sw $t9, 0x40($sp)
    sw $gp, 0x44($sp)
    mfhi $t0
    sw $t0, 0x48($sp)
    mflo $t0
    sw $t0, 0x4C($sp)
    sw $s0, 0x50($sp)
    sw $s1, 0x54($sp)
    sw $s2, 0x58($sp)
    sw $s3, 0x5C($sp)
    sw $s4, 0x60($sp)
    sw $s5, 0x64($sp)
    sw $s6, 0x68($sp)
    sw $s7, 0x6C($sp)
    addiu $a0, $zero, 3
    move $a1, $sp
    jal tf1_fobs_record
    nop
    lw $t0, 0x48($sp)
    mthi $t0
    lw $t0, 0x4C($sp)
    mtlo $t0
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0C($sp)
    lw $a3, 0x10($sp)
    lw $v0, 0x14($sp)
    lw $v1, 0x18($sp)
    lw $t0, 0x1C($sp)
    lw $t1, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2C($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3C($sp)
    lw $t9, 0x40($sp)
    lw $gp, 0x44($sp)
    addiu $sp, $sp, 0x90
    lui $at, %hi(g_tf1_fobs_target_3)
    lw $at, %lo(g_tf1_fobs_target_3)($at)
    jr $at
    nop
.end tf1_fobs_wrapper_3

.extern g_tf1_fobs_target_4
.globl tf1_fobs_wrapper_4
.ent tf1_fobs_wrapper_4
tf1_fobs_wrapper_4:
    addiu $sp, $sp, -0x90
    sw $ra, 0x00($sp)
    sw $a0, 0x04($sp)
    sw $a1, 0x08($sp)
    sw $a2, 0x0C($sp)
    sw $a3, 0x10($sp)
    sw $v0, 0x14($sp)
    sw $v1, 0x18($sp)
    sw $t0, 0x1C($sp)
    sw $t1, 0x20($sp)
    sw $t2, 0x24($sp)
    sw $t3, 0x28($sp)
    sw $t4, 0x2C($sp)
    sw $t5, 0x30($sp)
    sw $t6, 0x34($sp)
    sw $t7, 0x38($sp)
    sw $t8, 0x3C($sp)
    sw $t9, 0x40($sp)
    sw $gp, 0x44($sp)
    mfhi $t0
    sw $t0, 0x48($sp)
    mflo $t0
    sw $t0, 0x4C($sp)
    sw $s0, 0x50($sp)
    sw $s1, 0x54($sp)
    sw $s2, 0x58($sp)
    sw $s3, 0x5C($sp)
    sw $s4, 0x60($sp)
    sw $s5, 0x64($sp)
    sw $s6, 0x68($sp)
    sw $s7, 0x6C($sp)
    addiu $a0, $zero, 4
    move $a1, $sp
    jal tf1_fobs_record
    nop
    lw $t0, 0x48($sp)
    mthi $t0
    lw $t0, 0x4C($sp)
    mtlo $t0
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0C($sp)
    lw $a3, 0x10($sp)
    lw $v0, 0x14($sp)
    lw $v1, 0x18($sp)
    lw $t0, 0x1C($sp)
    lw $t1, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2C($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3C($sp)
    lw $t9, 0x40($sp)
    lw $gp, 0x44($sp)
    addiu $sp, $sp, 0x90
    lui $at, %hi(g_tf1_fobs_target_4)
    lw $at, %lo(g_tf1_fobs_target_4)($at)
    jr $at
    nop
.end tf1_fobs_wrapper_4

.extern g_tf1_fobs_target_5
.globl tf1_fobs_wrapper_5
.ent tf1_fobs_wrapper_5
tf1_fobs_wrapper_5:
    addiu $sp, $sp, -0x90
    sw $ra, 0x00($sp)
    sw $a0, 0x04($sp)
    sw $a1, 0x08($sp)
    sw $a2, 0x0C($sp)
    sw $a3, 0x10($sp)
    sw $v0, 0x14($sp)
    sw $v1, 0x18($sp)
    sw $t0, 0x1C($sp)
    sw $t1, 0x20($sp)
    sw $t2, 0x24($sp)
    sw $t3, 0x28($sp)
    sw $t4, 0x2C($sp)
    sw $t5, 0x30($sp)
    sw $t6, 0x34($sp)
    sw $t7, 0x38($sp)
    sw $t8, 0x3C($sp)
    sw $t9, 0x40($sp)
    sw $gp, 0x44($sp)
    mfhi $t0
    sw $t0, 0x48($sp)
    mflo $t0
    sw $t0, 0x4C($sp)
    sw $s0, 0x50($sp)
    sw $s1, 0x54($sp)
    sw $s2, 0x58($sp)
    sw $s3, 0x5C($sp)
    sw $s4, 0x60($sp)
    sw $s5, 0x64($sp)
    sw $s6, 0x68($sp)
    sw $s7, 0x6C($sp)
    addiu $a0, $zero, 5
    move $a1, $sp
    jal tf1_fobs_record
    nop
    lw $t0, 0x48($sp)
    mthi $t0
    lw $t0, 0x4C($sp)
    mtlo $t0
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0C($sp)
    lw $a3, 0x10($sp)
    lw $v0, 0x14($sp)
    lw $v1, 0x18($sp)
    lw $t0, 0x1C($sp)
    lw $t1, 0x20($sp)
    lw $t2, 0x24($sp)
    lw $t3, 0x28($sp)
    lw $t4, 0x2C($sp)
    lw $t5, 0x30($sp)
    lw $t6, 0x34($sp)
    lw $t7, 0x38($sp)
    lw $t8, 0x3C($sp)
    lw $t9, 0x40($sp)
    lw $gp, 0x44($sp)
    addiu $sp, $sp, 0x90
    lui $at, %hi(g_tf1_fobs_target_5)
    lw $at, %lo(g_tf1_fobs_target_5)($at)
    jr $at
    nop
.end tf1_fobs_wrapper_5
