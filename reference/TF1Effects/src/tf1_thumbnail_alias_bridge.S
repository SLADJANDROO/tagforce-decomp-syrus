/* TF1 EU: guarded custom-thumb routing, no atlas edits.
 * Original coordinate helper sees the verified donor descriptor when no
 * custom GIM is ready; otherwise return frame=0,u=0,v=0 for the independent
 * texture. A second call-site hook substitutes the *GIM pointer* in the
 * libehsys NID 0x1673F2B1 texture-binding call. Both are installed as a
 * pair, never independently, for each native scene PRX.
 */
.set noreorder
.set noat
.text
.align 2

/* Fallback wrapper kept for builds without THUMB_DIRECT_GIM. */
.macro THUMB_FORWARD diff
    lhu $v0, 0($a3)
    xori $v0, $v0, 4661
    bnez $v0, 1f
    addiu $v1, $ra, -\diff
    lui $a3, %hi(tf1_thumb_donor_descriptor)
    addiu $a3, $a3, %lo(tf1_thumb_donor_descriptor)
1:
    jr $v1
    nop
.endm

#ifndef TF1_THUMB_DIRECT_GIM
.globl tf1_thumb_wrapper_deck_select
.ent tf1_thumb_wrapper_deck_select
tf1_thumb_wrapper_deck_select:
    THUMB_FORWARD 0x1cc
.end tf1_thumb_wrapper_deck_select
.globl tf1_thumb_wrapper_deck_swap
.ent tf1_thumb_wrapper_deck_swap
tf1_thumb_wrapper_deck_swap:
    THUMB_FORWARD 0x188
.end tf1_thumb_wrapper_deck_swap
#else
.extern g_tf1_thumb_bind_mask
.extern g_tf1_thumb_texture_by_id
.extern g_tf1_thumb_registered_by_id
.extern g_tf1_thumb_coord_custom_hits
.extern g_tf1_thumb_bind_custom_hits
.extern g_tf1_thumb_bind_all_hits
.extern g_tf1_thumb_pending

/* Real ID-aware routing. Both arrays are immutable once the preload worker
 * finishes. No filesystem access, function call or heap work in the scene.
 * Index [0..2957] maps to external card IDs 4000..6957. */
.macro THUMB_COORD diff, bit, slot
    lui $v1, %hi(g_tf1_thumb_pending)
    addiu $v1, $v1, %lo(g_tf1_thumb_pending)
    sw $zero, \slot($v1)

    /* Original a3 points to the two-u16 native card descriptor. */
    lhu $v0, 0($a3)
    addiu $v0, $v0, -4000
    sltiu $v1, $v0, 2958
    beqz $v1, 2f
    nop
    lui $v1, %hi(g_tf1_thumb_registered_by_id)
    addiu $v1, $v1, %lo(g_tf1_thumb_registered_by_id)
    addu $v1, $v1, $v0
    lbu $v1, 0($v1)
    beqz $v1, 2f
    nop

    lui $v1, %hi(g_tf1_thumb_coord_custom_hits)
    lw $v0, %lo(g_tf1_thumb_coord_custom_hits)($v1)
    addiu $v0, $v0, 1
    sw $v0, %lo(g_tf1_thumb_coord_custom_hits)($v1)
    lui $v1, %hi(g_tf1_thumb_bind_mask)
    lw $v1, %lo(g_tf1_thumb_bind_mask)($v1)
    andi $v1, $v1, \bit
    beqz $v1, 1f
    nop

    lhu $v0, 0($a3)
    addiu $v0, $v0, -4000
    sll $v0, $v0, 2
    lui $v1, %hi(g_tf1_thumb_texture_by_id)
    addiu $v1, $v1, %lo(g_tf1_thumb_texture_by_id)
    addu $v1, $v1, $v0
    lw $v0, 0($v1)
    beqz $v0, 1f
    nop

    /* Hand off the precise pointer, not a boolean token. Each scene has its
     * own one-shot slot, reset even when a texture binding is skipped. */
    lui $v1, %hi(g_tf1_thumb_pending)
    addiu $v1, $v1, %lo(g_tf1_thumb_pending)
    sw $v0, \slot($v1)
    sh $zero, 0($a0)
    sh $zero, 0($a1)
    sh $zero, 0($a2)
    jr $ra
    nop
1:
    /* Missing thumbnail -> donor preview. Never modify the descriptor. */
    lui $a3, %hi(tf1_thumb_donor_descriptor)
    addiu $a3, $a3, %lo(tf1_thumb_donor_descriptor)
2:
    addiu $v1, $ra, -\diff
    jr $v1
    nop
.endm

/* The binder receives a texture pointer in a1 (the JAL delay slot sets
 * a1 from s0). The original card descriptor is NOT in s2 here: s2 is
 * caller a3, while the coordinate helper's a3 came from caller t1.
 * Consume only the request marker created by the coordinate hook. */
.macro THUMB_BIND bit, slot, delta
    lui $v1, %hi(g_tf1_thumb_bind_all_hits)
    lw $v0, %lo(g_tf1_thumb_bind_all_hits)($v1)
    addiu $v0, $v0, 1
    sw $v0, %lo(g_tf1_thumb_bind_all_hits)($v1)

    lui $v1, %hi(g_tf1_thumb_pending)
    addiu $v1, $v1, %lo(g_tf1_thumb_pending)
    lw $v0, \slot($v1)
    sw $zero, \slot($v1)
    beqz $v0, 1f
    nop
    lui $v1, %hi(g_tf1_thumb_bind_mask)
    lw $v1, %lo(g_tf1_thumb_bind_mask)($v1)
    andi $v1, $v1, \bit
    beqz $v1, 1f
    nop
    /* v0 is the exact immutable texture pointer written by the matching
     * coordinate call. Neither the binder's a3 nor s2 contains the card ID. */
    move $a1, $v0
    move $a2, $zero
    lui $v1, %hi(g_tf1_thumb_bind_custom_hits)
    lw $v0, %lo(g_tf1_thumb_bind_custom_hits)($v1)
    addiu $v0, $v0, 1
    sw $v0, %lo(g_tf1_thumb_bind_custom_hits)($v1)
1:
    li $v1, \delta
    addu $v1, $v1, $ra
    jr $v1
    nop
.endm
.globl tf1_thumb_wrapper_deck
.ent tf1_thumb_wrapper_deck
tf1_thumb_wrapper_deck:
    THUMB_COORD 0x1cc, 1, 0
.end tf1_thumb_wrapper_deck
.globl tf1_thumb_wrapper_select
.ent tf1_thumb_wrapper_select
tf1_thumb_wrapper_select:
    THUMB_COORD 0x1cc, 2, 4
.end tf1_thumb_wrapper_select
.globl tf1_thumb_wrapper_deck_swap
.ent tf1_thumb_wrapper_deck_swap
tf1_thumb_wrapper_deck_swap:
    THUMB_COORD 0x188, 4, 8
.end tf1_thumb_wrapper_deck_swap
.globl tf1_thumb_wrapper_recipe
.ent tf1_thumb_wrapper_recipe
tf1_thumb_wrapper_recipe:
    THUMB_COORD 0x1cc, 8, 12
.end tf1_thumb_wrapper_recipe
.globl tf1_thumb_bind_deck
.ent tf1_thumb_bind_deck
tf1_thumb_bind_deck:
    THUMB_BIND 1, 0, 0x9878
.end tf1_thumb_bind_deck
.globl tf1_thumb_bind_select
.ent tf1_thumb_bind_select
tf1_thumb_bind_select:
    THUMB_BIND 2, 4, 0x125c8
.end tf1_thumb_bind_select
.globl tf1_thumb_bind_swap
.ent tf1_thumb_bind_swap
tf1_thumb_bind_swap:
    THUMB_BIND 4, 8, 0x387c
.end tf1_thumb_bind_swap
.globl tf1_thumb_bind_recipe
.ent tf1_thumb_bind_recipe
tf1_thumb_bind_recipe:
    THUMB_BIND 8, 12, 0x6c14
.end tf1_thumb_bind_recipe
#endif
