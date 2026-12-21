/* 5G10.52: replace exactly 0x1F1B4 (B) and 0x1F1B8 (LW).
 * The preceding original native ID comparisons are not changed.
 * Entered only from native non-match path; no producer-side Lua.
 * Custom route resumes at native 0x1F1C8, and otherwise emulates
 * the overwritten delay-slot LW then resumes at native 0x1F218. */
.set noreorder
.set noat
.text
.align 2
.extern tf1_flp_match
.extern g_tf1_flp_match_pc
.extern g_tf1_flp_fallthrough_pc
.globl tf1_flp_bridge
.ent tf1_flp_bridge
tf1_flp_bridge:
    /* $v0 contains the extracted card ID at this whitelist fallback. */
    /* Preserve native execution context across the non-original C check. */
    addiu $sp, $sp, -0x90
    sw $ra,  0x00($sp)
    sw $a0,  0x04($sp)
    sw $a1,  0x08($sp)
    sw $a2,  0x0c($sp)
    sw $a3,  0x10($sp)
    sw $v0,  0x14($sp)
    sw $v1,  0x18($sp)
    sw $t0,  0x1c($sp)
    sw $t1,  0x20($sp)
    sw $t2,  0x24($sp)
    sw $t3,  0x28($sp)
    sw $t4,  0x2c($sp)
    sw $t5,  0x30($sp)
    sw $t6,  0x34($sp)
    sw $t7,  0x38($sp)
    sw $t8,  0x3c($sp)
    sw $t9,  0x40($sp)
    sw $gp,  0x44($sp)
    mfhi $t0
    sw $t0, 0x48($sp)
    mflo $t0
    sw $t0, 0x4c($sp)
    sw $s0, 0x50($sp)
    sw $s1, 0x54($sp)
    sw $s2, 0x58($sp)
    sw $s3, 0x5c($sp)
    sw $s4, 0x60($sp)
    sw $s5, 0x64($sp)
    sw $s6, 0x68($sp)
    sw $s7, 0x6c($sp)
    sw $fp, 0x70($sp)
    sw $at, 0x74($sp)
    move $a0, $v0
    jal tf1_flp_match
    nop
    sw $v0, 0x78($sp)
    lw $t0, 0x48($sp)
    mthi $t0
    lw $t0, 0x4c($sp)
    mtlo $t0
    lw $ra, 0x00($sp)
    lw $a0, 0x04($sp)
    lw $a1, 0x08($sp)
    lw $a2, 0x0c($sp)
    lw $a3, 0x10($sp)
    lw $v0, 0x14($sp)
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
    lw $gp, 0x44($sp)
    lw $s0, 0x50($sp)
    lw $s1, 0x54($sp)
    lw $s2, 0x58($sp)
    lw $s3, 0x5c($sp)
    lw $s4, 0x60($sp)
    lw $s5, 0x64($sp)
    lw $s6, 0x68($sp)
    lw $s7, 0x6c($sp)
    lw $fp, 0x70($sp)
    lw $at, 0x78($sp)    /* branch decision kept temporarily in $at */
    addiu $sp, $sp, 0x90
    bnez $at, 1f
    nop
    /* Restore original B delay slot: lw $v0,0($s0). The original branch
     * was always taken on this path, to +0x1F218. */
    lw $v0, 0($s0)
    /* Original non-match resumes with +1F218. */
    lui $at, %hi(g_tf1_flp_fallthrough_pc)
    lw $at, %lo(g_tf1_flp_fallthrough_pc)($at)
    jr $at
    nop
1:
    /* Custom-only match follows native whitelist path +1F1C8 and
     * generates the existing Group-1 Flip self-request (event 0x07). */
    lui $at, %hi(g_tf1_flp_match_pc)
    lw $at, %lo(g_tf1_flp_match_pc)($at)
    jr $at
    nop
.end tf1_flp_bridge
