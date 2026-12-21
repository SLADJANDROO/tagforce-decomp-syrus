#include "constants.h"
.set noreorder
.set noat
.text
.align 2
.extern g_tf1_duel_text_addr
.extern tf1_stat_continuous_dispatch
.globl tf1_stat_continuous_hook
.ent tf1_stat_continuous_hook
tf1_stat_continuous_hook:
    # Native frame remains at sp+256; preserve all volatile and FP state.
    addiu $sp, $sp, -256
    sw $at, 0($sp)
    sw $v0, 4($sp)
    sw $v1, 8($sp)
    sw $a0, 12($sp)
    sw $a1, 16($sp)
    sw $a2, 20($sp)
    sw $a3, 24($sp)
    sw $t0, 28($sp)
    sw $t1, 32($sp)
    sw $t2, 36($sp)
    sw $t3, 40($sp)
    sw $t4, 44($sp)
    sw $t5, 48($sp)
    sw $t6, 52($sp)
    sw $t7, 56($sp)
    sw $t8, 60($sp)
    sw $t9, 64($sp)
    sw $ra, 68($sp)
    sw $gp, 72($sp)
    mfhi $t0
    sw $t0, 76($sp)
    mflo $t0
    sw $t0, 80($sp)
    cfc1 $t0, $31
    sw $t0, 240($sp)
    swc1 $f0, 112($sp)
    swc1 $f1, 116($sp)
    swc1 $f2, 120($sp)
    swc1 $f3, 124($sp)
    swc1 $f4, 128($sp)
    swc1 $f5, 132($sp)
    swc1 $f6, 136($sp)
    swc1 $f7, 140($sp)
    swc1 $f8, 144($sp)
    swc1 $f9, 148($sp)
    swc1 $f10, 152($sp)
    swc1 $f11, 156($sp)
    swc1 $f12, 160($sp)
    swc1 $f13, 164($sp)
    swc1 $f14, 168($sp)
    swc1 $f15, 172($sp)
    swc1 $f16, 176($sp)
    swc1 $f17, 180($sp)
    swc1 $f18, 184($sp)
    swc1 $f19, 188($sp)
    swc1 $f20, 192($sp)
    swc1 $f21, 196($sp)
    swc1 $f22, 200($sp)
    swc1 $f23, 204($sp)
    swc1 $f24, 208($sp)
    swc1 $f25, 212($sp)
    swc1 $f26, 216($sp)
    swc1 $f27, 220($sp)
    swc1 $f28, 224($sp)
    swc1 $f29, 228($sp)
    swc1 $f30, 232($sp)
    swc1 $f31, 236($sp)
    lw $a0, 428($sp)
    lw $a1, 424($sp)
    move $a2, $s4
    move $a3, $s7
    lw $t0, 4($sp)
    addiu $t1, $sp, 84
    jal tf1_stat_continuous_dispatch
    nop
    sw $v0, 92($sp)
    lwc1 $f0, 112($sp)
    lwc1 $f1, 116($sp)
    lwc1 $f2, 120($sp)
    lwc1 $f3, 124($sp)
    lwc1 $f4, 128($sp)
    lwc1 $f5, 132($sp)
    lwc1 $f6, 136($sp)
    lwc1 $f7, 140($sp)
    lwc1 $f8, 144($sp)
    lwc1 $f9, 148($sp)
    lwc1 $f10, 152($sp)
    lwc1 $f11, 156($sp)
    lwc1 $f12, 160($sp)
    lwc1 $f13, 164($sp)
    lwc1 $f14, 168($sp)
    lwc1 $f15, 172($sp)
    lwc1 $f16, 176($sp)
    lwc1 $f17, 180($sp)
    lwc1 $f18, 184($sp)
    lwc1 $f19, 188($sp)
    lwc1 $f20, 192($sp)
    lwc1 $f21, 196($sp)
    lwc1 $f22, 200($sp)
    lwc1 $f23, 204($sp)
    lwc1 $f24, 208($sp)
    lwc1 $f25, 212($sp)
    lwc1 $f26, 216($sp)
    lwc1 $f27, 220($sp)
    lwc1 $f28, 224($sp)
    lwc1 $f29, 228($sp)
    lwc1 $f30, 232($sp)
    lwc1 $f31, 236($sp)
    lw $t0, 240($sp)
    ctc1 $t0, $31
    lw $t0, 76($sp)
    mthi $t0
    lw $t0, 80($sp)
    mtlo $t0
    lw $at, 0($sp)
    lw $a1, 16($sp)
    lw $a2, 20($sp)
    lw $a3, 24($sp)
    lw $t0, 28($sp)
    lw $t1, 32($sp)
    lw $t2, 36($sp)
    lw $t3, 40($sp)
    lw $t4, 44($sp)
    lw $t5, 48($sp)
    lw $t6, 52($sp)
    lw $t7, 56($sp)
    lw $t8, 60($sp)
    lw $t9, 64($sp)
    lw $ra, 68($sp)
    lw $gp, 72($sp)
    lw $v0, 92($sp)
    bnez $v0, tf1_continuous_apply
    nop
    # Replay displaced li/beql, including its conditional delay-slot load.
    lw $v0, 4($sp)
    li $v1, 6780
    beq $v0, $v1, tf1_continuous_vanilla_taken
    nop
    li $a0, 0xED65C
    b tf1_continuous_jump
    nop
tf1_continuous_vanilla_taken:
    lw $v0, 428($sp)
    sw $v0, 4($sp)
    li $a0, 0xED8B8
    b tf1_continuous_jump
    nop
tf1_continuous_apply:
    lw $v0, 84($sp)
    addu $s8, $s8, $v0
    lw $v1, 88($sp)
    lw $v0, 448($sp)
    addu $v0, $v0, $v1
    sw $v0, 448($sp)
    lw $v1, 8($sp)
    li $a0, 0xED8D8
tf1_continuous_jump:
    lui $v0, %hi(g_tf1_duel_text_addr)
    lw $v0, %lo(g_tf1_duel_text_addr)($v0)
    addu $v0, $v0, $a0
    lw $a0, 12($sp)
    addiu $sp, $sp, 256
    jr $v0
    lw $v0, -252($sp)
.end tf1_stat_continuous_hook
