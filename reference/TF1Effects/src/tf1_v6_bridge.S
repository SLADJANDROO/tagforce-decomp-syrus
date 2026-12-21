#include "constants.h"

.set noreorder
.set noat
.text
.align 2

.extern g_tf1_duel_text_addr
.extern g_tf1_custom_group_table
.extern g_tf1_custom_group_count

/*
 * ABI-preserving custom lookup.
 *
 * Original callers keep t1/t2/t3 live across modduel_eng+0x48D74 even
 * though those registers are caller-saved by the normal C ABI. Therefore
 * this hook remains a leaf assembly function and never touches t1/t2/t3.
 *
 * The effective group is (byte3 >> 4) & 3. Selection mirrors the original,
 * including the group-2/event-code-0x23 proxy that searches group 0.
 */
.globl tf1_lookup_hook_asm
.ent tf1_lookup_hook_asm
tf1_lookup_hook_asm:
    addiu $sp, $sp, -8
    sw    $a0, 0($sp)

    lbu   $a2, TF1_LOOKUP_GROUP_FLAGS_OFFSET($a0)
    lhu   $v1, TF1_LOOKUP_CARD_ID_OFFSET($a0)
    sll   $a2, $a2, 26
    srl   $a2, $a2, 30

#ifdef TF1_LUA_MINIMAL_TEST
    /* Read-only MIPS lookup trace. a1/t0 are dead here; t1/t2/t3 untouched. */
    lui   $a1, %hi(g_tf1_diag_5g2_total)
    lw    $t0, %lo(g_tf1_diag_5g2_total)($a1)
    addiu $t0, $t0, 1
    sw    $t0, %lo(g_tf1_diag_5g2_total)($a1)
#endif

    addiu $a1, $zero, 2
    bne   $a2, $a1, tf1_custom_group_ready
    nop

    /* event code = (halfword_at_2 >> 6) & 0x3F */
    lhu   $a1, 2($a0)
    sll   $a1, $a1, 20
    srl   $a1, $a1, 26
    addiu $a0, $zero, TF1_LOOKUP_GROUP2_PROXY_EVENT_CODE
    bne   $a1, $a0, tf1_custom_group_ready
    nop
    move  $a2, $zero

tf1_custom_group_ready:
#ifdef TF1_LUA_MINIMAL_TEST
    /* Histogram of the effective lookup group for card 4348 only. */
    addiu $a1, $zero, 4348
    bne   $v1, $a1, tf1_5g2_skip_card_trace
    nop
    sll   $a1, $a2, 2
    lui   $t0, %hi(g_tf1_diag_5g2_groups)
    addiu $t0, $t0, %lo(g_tf1_diag_5g2_groups)
    addu  $a1, $t0, $a1
    lw    $t0, 0($a1)
    addiu $t0, $t0, 1
    sw    $t0, 0($a1)
tf1_5g2_skip_card_trace:
#endif
    sll   $a2, $a2, 2

    lui   $a1, %hi(g_tf1_custom_group_count)
    addiu $a1, $a1, %lo(g_tf1_custom_group_count)
    addu  $a1, $a1, $a2
    lw    $t0, 0($a1)
    beqz  $t0, tf1_lookup_vanilla
    nop
    addiu $t0, $t0, -1

    lui   $a1, %hi(g_tf1_custom_group_table)
    addiu $a1, $a1, %lo(g_tf1_custom_group_table)
    addu  $a1, $a1, $a2
    lw    $a3, 0($a1)

    /* Closed-interval lower_bound, matching the original lookup shape. */
    move  $v0, $zero

tf1_custom_search_test:
    slt   $a0, $v0, $t0
    beqz  $a0, tf1_custom_search_done
    addu  $a0, $v0, $t0

    srl   $a1, $a0, 1
    sll   $a0, $a1, 1
    addu  $a0, $a0, $a1
    sll   $a0, $a0, 3
    addu  $a0, $a3, $a0
    lw    $a0, 0($a0)
    sltu  $a2, $a0, $v1
    beqz  $a2, tf1_custom_take_lower_half
    nop

    b     tf1_custom_search_test
    addiu $v0, $a1, 1

tf1_custom_take_lower_half:
    b     tf1_custom_search_test
    move  $t0, $a1

tf1_custom_search_done:
    sll   $a0, $v0, 1
    addu  $a0, $a0, $v0
    sll   $a0, $a0, 3
    addu  $a0, $a3, $a0
    lw    $a2, 0($a0)
    bne   $v1, $a2, tf1_lookup_vanilla
    nop

#ifdef TF1_LUA_MINIMAL_TEST
    /* Exact record match, before returning to the native scheduler. */
    lui   $a1, %hi(g_tf1_diag_5g2_match)
    lw    $t0, %lo(g_tf1_diag_5g2_match)($a1)
    addiu $t0, $t0, 1
    sw    $t0, %lo(g_tf1_diag_5g2_match)($a1)
#endif
    move  $v0, $a0
    addiu $sp, $sp, 8
    jr    $ra
    nop

tf1_lookup_vanilla:
    lw    $a0, 0($sp)
    addiu $sp, $sp, 8

    /* Replay the two instructions overwritten at modduel_eng+0x48D74. */
    lbu   $a2, TF1_LOOKUP_GROUP_FLAGS_OFFSET($a0)
    lhu   $v1, TF1_LOOKUP_CARD_ID_OFFSET($a0)

    /* Resume the pristine lookup at modduel_eng+0x48D7C. */
    lui   $a1, %hi(g_tf1_duel_text_addr)
    lw    $a1, %lo(g_tf1_duel_text_addr)($a1)
    lui   $v0, (TF1_LOOKUP_CONTINUE_OFFSET >> 16)
    ori   $v0, $v0, (TF1_LOOKUP_CONTINUE_OFFSET & 0xFFFF)
    addu  $v0, $v0, $a1
    jr    $v0
    nop
.end tf1_lookup_hook_asm
