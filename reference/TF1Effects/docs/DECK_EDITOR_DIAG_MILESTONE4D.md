# TF1Effects – Milestone 4D (DECK DIAGNOSTIC ONLY)

This builds on the Milestone 4C locale-aware PSPModBase plugin. This test
**intentionally disables the new card** while leaving the eight CardInfo
RAM-table replacements active. Its sole purpose is to determine whether
an editor failure is caused by exposing external ID 4661/internal index 2480
or by the global CardInfo table-pointer replacements themselves.

## Test build (Fedora + PSPDEV Docker)

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 DB_DIAG_HIDE_ID=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

Install the newly generated PRX, restart PPSSPP fully without savestate,
then **try opening only the Deck Editor**. Do not enter the password machine;
`22222222` is *intentionally unavailable* in this diagnostic build. Do not
save the game. The original ISO and original assets are never changed.

Log confirmation:

```
[TF1M] DIAGNOSTIC: DB overlay attached, card 4661 deliberately HIDDEN
```

Interpretation:

- Editor opens: making 4661 visible through `CARD_IntID` is necessary for the
  regression in the tested configuration. Investigate missing deck thumbnail,
  editor's hardcoded record bounds, ownership and rental-index integrations.
- Editor fails: the issue is already present when publishing cloned CardInfo
  pointers without exposing 4661. Investigate root layout, table lifetimes,
  loading races and consumers of replaced pointers before working on art.
- Log line absent: the test is invalid (overlay not attached); collect TF1M
  runtime entries instead.

Only PSPDEV linking and an actual PPSSPP test can prove live behavior.
