/* TF1 EU modselect_card+0xB98: bypass 0x8031 sorted lookup only for
 * discovered custom external IDs, preserving the original search for vanilla.
 * The caller's a1 is still the password/unlock gate. */
.set noreorder
.set noat
.text
.align 2
.extern g_tf1_rental_binary_search_continue
.extern g_tf1_custom_card_states
.extern g_tf1_custom_card_state_count
.globl tf1_rental_binary_search_bridge
.ent tf1_rental_binary_search_bridge
tf1_rental_binary_search_bridge:
    addiu $sp, $sp, -0x10
    sw $t0, 0($sp)
    sw $t1, 4($sp)
    sw $v1, 8($sp)
    andi $v0, $a0, 0xffff
    lui $t1, %hi(g_tf1_custom_card_state_count)
    lw $t1, %lo(g_tf1_custom_card_state_count)($t1)
    beqz $t1, 2f
    nop
    lui $t0, %hi(g_tf1_custom_card_states)
    addiu $t0, $t0, %lo(g_tf1_custom_card_states)
1:
    lw $v1, 0($t0)
    beq $v0, $v1, 3f
    nop
    addiu $t0, $t0, 8
    addiu $t1, $t1, -1
    bnez $t1, 1b
    nop
2:
    lw $t0, 0($sp)
    lw $t1, 4($sp)
    lw $v1, 8($sp)
    addiu $sp, $sp, 0x10
    beqz $a1, 4f
    move $v0, $zero
    /* Original replaced instruction sequence bnez a1; move v0,zero. */
    lui $v1, %hi(g_tf1_rental_binary_search_continue)
    lw $v1, %lo(g_tf1_rental_binary_search_continue)($v1)
    jr $v1
    nop
3:
    /* The original bit-0 password unlock check (a1) is never bypassed. */
    beqz $a1, 5f
    nop
    andi $v0, $a0, 0xffff
    b 6f
    nop
5:
    move $v0, $zero
6:
    lw $t0, 0($sp)
    lw $t1, 4($sp)
    lw $v1, 8($sp)
    addiu $sp, $sp, 0x10
    jr $ra
    nop
4:
    jr $ra
    nop
.end tf1_rental_binary_search_bridge
