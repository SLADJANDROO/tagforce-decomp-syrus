#include "constants.h"

.set noreorder
.set noat
.text
.align 2

/* Adapt the nonstandard fifth t0 argument of modduel_eng+0x675CC. */
.globl tf1_call_hand_cost_feasibility
.ent tf1_call_hand_cost_feasibility
tf1_call_hand_cost_feasibility:
    move  $t9, $a0
    move  $a0, $a1
    move  $a1, $a2
    move  $a2, $a3
    move  $a3, $zero
    move  $t0, $zero
    jr    $t9
    nop
.end tf1_call_hand_cost_feasibility
