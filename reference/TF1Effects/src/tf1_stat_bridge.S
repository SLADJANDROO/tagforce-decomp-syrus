#include "constants.h"
.set noreorder
.set noat
.text
.align 2
.extern g_tf1_duel_text_addr
.globl tf1_stat_additive_hook
.ent tf1_stat_additive_hook
tf1_stat_additive_hook:
    /* Native unknown-key fallback: v1=key, s0=value, s1=ATK accumulator,
     * s5=DEF accumulator. Preserve all other registers, including v0/a0. */
    addiu $sp, $sp, -8
    sw $v0, 0($sp)
    sw $a0, 4($sp)
    ori $v0,$zero,0x2000
    beq $v1,$v0,tf1_transform_set_atk
    nop
    ori $v0,$zero,0x2001
    beq $v1,$v0,tf1_transform_set_def
    nop
    ori $v0,$zero,0x2002
    beq $v1,$v0,tf1_transform_half_atk
    nop
    ori $v0,$zero,0x2003
    beq $v1,$v0,tf1_transform_double_atk
    nop
    ori $v0,$zero,0x2004
    beq $v1,$v0,tf1_transform_half_def
    nop
    ori $v0,$zero,0x2005
    beq $v1,$v0,tf1_transform_swap_current
    nop
    andi $v0, $v1, 0x6000
    addiu $a0, $zero, 0x6000
    bne $v0, $a0, tf1_stat_continue
    nop
    srl $v0, $v1, 10
    andi $v0, $v0, 7
    addiu $a0, $zero, 1
    beq $v0, $a0, tf1_stat_attack_add
    nop
    addiu $a0, $zero, 2
    beq $v0, $a0, tf1_stat_attack_sub
    nop
    addiu $a0, $zero, 3
    beq $v0, $a0, tf1_stat_defense_add
    nop
    addiu $a0, $zero, 4
    beq $v0, $a0, tf1_stat_defense_sub
    nop
    addiu $a0, $zero, 5
    beq $v0, $a0, tf1_stat_both_add
    nop
    addiu $a0, $zero, 6
    beq $v0, $a0, tf1_stat_both_sub
    nop
    b tf1_stat_continue
    nop
 tf1_stat_attack_add:
    addu $s1, $s1, $s0
    b tf1_stat_continue
    nop
 tf1_stat_attack_sub:
    subu $s1, $s1, $s0
    b tf1_stat_continue
    nop
 tf1_stat_defense_add:
    addu $s5, $s5, $s0
    b tf1_stat_continue
    nop
 tf1_stat_defense_sub:
    subu $s5, $s5, $s0
    b tf1_stat_continue
    nop
 tf1_stat_both_add:
    addu $s1, $s1, $s0
    addu $s5, $s5, $s0
    b tf1_stat_continue
    nop
 tf1_stat_both_sub:
    subu $s1, $s1, $s0
    subu $s5, $s5, $s0
    b tf1_stat_continue
    nop
 tf1_transform_set_atk:
    lw $v0,0xBC($sp)
    bne $v0,$zero,tf1_stat_continue
    nop
    sw $s0,0x14($s3)
    move $s1,$zero
    move $s2,$zero
    move $fp,$zero
    b tf1_stat_continue
    nop
 tf1_transform_set_def:
    sw $s0,0x18($s3)
    sw $zero,0xC8($sp)
    move $s5,$zero
    move $s6,$zero
    b tf1_stat_continue
    nop
 tf1_transform_half_atk:
    lw $v0,0xBC($sp)
    bne $v0,$zero,tf1_stat_continue
    nop
    lw $v0,0x14($s3)
    addu $v0,$v0,$s1
    addu $v0,$v0,$s2
    addu $v0,$v0,$fp
    addiu $v0,$v0,1
    sra $v0,$v0,1
    sw $v0,0x14($s3)
    move $s1,$zero
    move $s2,$zero
    move $fp,$zero
    b tf1_stat_continue
    nop
 tf1_transform_double_atk:
    lw $v0,0xBC($sp)
    bne $v0,$zero,tf1_stat_continue
    nop
    lw $v0,0x14($s3)
    addu $v0,$v0,$s1
    addu $v0,$v0,$s2
    addu $v0,$v0,$fp
    sll $v0,$v0,1
    sw $v0,0x14($s3)
    move $s1,$zero
    move $s2,$zero
    move $fp,$zero
    b tf1_stat_continue
    nop
 tf1_transform_half_def:
    lw $v0,0xBC($sp)
    bne $v0,$zero,tf1_stat_continue
    nop
    lw $v0,0x18($s3)
    addu $v0,$v0,$s5
    addu $v0,$v0,$s6
    lw $a0,0xC8($sp)
    addu $v0,$v0,$a0
    addiu $v0,$v0,1
    sra $v0,$v0,1
    sw $v0,0x18($s3)
    sw $zero,0xC8($sp)
    move $s5,$zero
    move $s6,$zero
    b tf1_stat_continue
    nop
 tf1_transform_swap_current:
    lw $v0,0xBC($sp)
    bne $v0,$zero,tf1_stat_continue
    nop
    lw $v0,0x14($s3)
    addu $v0,$v0,$s1
    addu $v0,$v0,$s2
    addu $v0,$v0,$fp
    lw $a0,0x18($s3)
    addu $a0,$a0,$s5
    addu $a0,$a0,$s6
    sw $v0,0x18($s3)
    lw $v0,0xC8($sp)
    addu $a0,$a0,$v0
    sw $a0,0x14($s3)
    sw $zero,0xC8($sp)
    move $s1,$zero
    move $s2,$zero
    move $fp,$zero
    move $s5,$zero
    move $s6,$zero
 tf1_stat_continue:
    lui $v0, %hi(g_tf1_duel_text_addr)
    lw $v0, %lo(g_tf1_duel_text_addr)($v0)
    lui $a0, 0x000E
    ori $a0, $a0, 0xE264
    addu $v0, $v0, $a0
    lw $a0, 4($sp)
    addiu $sp, $sp, 8
    jr $v0
    lw $v0, -8($sp)
.end tf1_stat_additive_hook
