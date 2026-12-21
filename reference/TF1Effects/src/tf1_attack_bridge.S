    .set noreorder
    .text
    .align 2
    .globl tf1_attack_original
    .ent tf1_attack_original
tf1_attack_original:
    addiu $sp,$sp,-32
    sw $ra,28($sp)
    lui $t9,%hi(g_tf1_duel_text_addr)
    lw $t9,%lo(g_tf1_duel_text_addr)($t9)
    lui $v0,0xE
    ori $v0,$v0,0x499C
    addu $t9,$t9,$v0
    jr $t9
    nop
    .end tf1_attack_original
