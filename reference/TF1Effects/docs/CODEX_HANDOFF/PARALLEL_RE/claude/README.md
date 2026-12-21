# Consegne Claude

| Lotto | Scheda | Replay |
|---|---|---|
| A · CMD `0x38` | [A_CMD38.md](A_CMD38.md) | `replay_A_cmd38.py` |
| B · CMD `0x47`, record 4400 | [B_CMD47_4400.md](B_CMD47_4400.md) | `replay_B_cmd47_battle.py` |
| C · Speciale `0xBACCC` | [C_SPECIAL_BACCC.md](C_SPECIAL_BACCC.md) | `replay_C_special_baccc.py` |

Riproduzione, dalla radice del repo: `for t in A_cmd38 B_cmd47_battle C_special_baccc; do python3 docs/CODEX_HANDOFF/PARALLEL_RE/claude/replay_$t.py; done`.
Vedi il [modello](../MODELLO.md).
