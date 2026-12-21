/* Inline replacement of EBOOT+0x4E2E0: lw v0,0xc8(a0); addu v0,v0,a0
 * Continue with the exact original instruction stream reconstructed below.
 * No original game file is modified; hooked addresses are checked in main.c.
 */
.set noreorder
.set noat
.text
.align 2
.extern tf1_graphics_ram_on_lookup
.globl tf1_graphics_ram_getter_hook
.ent tf1_graphics_ram_getter_hook
tf1_graphics_ram_getter_hook:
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
    jal tf1_graphics_ram_on_lookup
    nop
    lw $t0, 0x44($sp)
    mthi $t0
    lw $t0, 0x48($sp)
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
    addiu $sp, $sp, 0x80
    lw $v0, 0xc8($a0)
    addu $v0, $v0, $a0
    jr $ra
    addiu $v0, $v0, 0xac
.end tf1_graphics_ram_getter_hook
