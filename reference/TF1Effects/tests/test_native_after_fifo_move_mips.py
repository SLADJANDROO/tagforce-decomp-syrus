#!/usr/bin/env python3
from native_after_move_cases import fifo_move, special_enqueue_admission, special_result_replacement
if __name__ == '__main__':
 count=fifo_move()
 print(f'PASS 5G10.178:{count} original fifo_move cases;controlled external leaves,host-only')
 count=fifo_move(second_from_deck=True)
 print(f'PASS 5G10.464:{count} native FIFO transitions from Hand to Deck provenance')
 count=special_enqueue_admission()
 print(f'PASS 5G10.468:{count} native Special producer enqueue admission contrasts')
 count=special_result_replacement()
 print(f'PASS 5G10.469:{count} replaced subject counterexamples after a rejected enqueue')
