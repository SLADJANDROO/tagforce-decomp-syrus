    .set noreorder
    .text
    .macro ORIGINAL name,frame,save,low
    .align 2
    .globl \name
    .ent \name
\name:
    addiu $sp,$sp,-\frame
    sw $ra,\save($sp)
    lui $t9,%hi(g_tf1_duel_text_addr)
    lw $t9,%lo(g_tf1_duel_text_addr)($t9)
    lui $v0,0xE
    ori $v0,$v0,\low
    addu $t9,$t9,$v0
    jr $t9
    nop
    .end \name
    .endm
    ORIGINAL tf1_restrict_position_original,32,28,0x4420
    ORIGINAL tf1_restrict_release_original,32,28,0x2F10
    ORIGINAL tf1_restrict_destruction_original,32,28,0x8298
    ORIGINAL tf1_restrict_control_original,16,12,0x7B60
    ORIGINAL tf1_restrict_target_original,16,12,0x80B4
    ORIGINAL tf1_restrict_banish_original,16,12,0x8594
