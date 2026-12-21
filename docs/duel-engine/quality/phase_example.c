#include <stdbool.h>
#include <stdio.h>

/* Synthetic two-side adapter. Invalid input must never grant an opponent response. */
static bool is_opponent_turn(unsigned viewer_side, unsigned active_side) {
    return viewer_side < 2 && active_side < 2 && viewer_side != active_side;
}

int main(void) {
    if (!is_opponent_turn(0, 1) || !is_opponent_turn(1, 0) || is_opponent_turn(0, 0) ||
        is_opponent_turn(1, 1)) {
        return 1;
    }
    puts("valid_sides");
    if (is_opponent_turn(2, 0) || is_opponent_turn(0, 2)) {
        return 1;
    }
    puts("invalid_sides");
    return 0;
}
