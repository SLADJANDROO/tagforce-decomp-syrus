# TF1Effects — Milestone 4C: language-aware CardInfo RAM overlay

**Purpose:** Fix the user-verified regression where `22222222` finds Custom Dragon (4661) in **Italian** but fails with the **English** game language.

## Root cause

- Milestone 4B checked the terminal `CARD_Indx` record against **Italian-only** `CARD_Name_I.bin` length 97,132 and `CARD_Desc_I.bin` length 915,728.
- The original English CardInfo has lengths **85,780** and **801,952**, so the readiness check never completed and the database overlay did not install.
- The correct EBOOT root-pointer location is `modehsys + 0xE9718` (the 4B ZIP still carried `+0xF9718` and users patched their local copy separately). Both defects are fixed here.

## Verification against original game content

The size pairs below were read from the actual EHP member records **and** independently confirmed against the terminal `CARD_Indx` entry (index 2480). The native `CARD_IntID[4661 - 4000]` slot is zero in all six archives; `CARD_Prop`, `CARD_IntID`, `CARD_Genre` and `CARD_Pass` have the same record layout.

| Original archive | Name bytes | Description bytes |
|---|---:|---:|
| `cardinfo_eng.ehp` | 85780 | 801952 |
| `cardinfo_ita.ehp` | 97132 | 915728 |
| `cardinfo_fra.ehp` | 97492 | 912824 |
| `cardinfo_ger.ehp` | 93844 | 965408 |
| `cardinfo_spa.ehp` | 98832 | 892020 |
| `cardinfo_jpn.ehp` | 82964 | 735008 |

The plugin accepts only one of the six **exact verified pairs**, rather than trusting arbitrary offsets as memory lengths. Allocations, copies and appended text-index positions derive from the active language. All files of the game are left untouched.

**Known limitation:** Switching language while the game is already running will not rebuild existing clones. The reattachment path refuses mismatched locales instead of publishing stale-language strings. **Restart PPSSPP after changing language.** The authored new-card name and description are English in all locales; native vanilla content remains localized.

## Build

```sh
make ACTIVE_NEW_CARD_IDS=4661 CARD_DB_ENABLE=1 IMAGE_PROBE=1 IMAGE_NEW_CARD_DONOR=1 PASSWORD_PROBE=0 PASSWORD_DONOR_TEST=0 package
```

Install `release/PSP/PLUGINS/TF1Effects/TF1Effects.prx`, exit PPSSPP fully, then launch the original EU game in English. Do not load an old savestate. Back up your save and avoid overwriting it; deck ownership, image atlas and saving of native new Card IDs are **not yet verified**.

Look for:

```text
[TF1M] card DB RAM overlay result=0 id=4661 pwd=22222222
[TF1M] card DB source lengths name=85780 desc=801952
```

Then enter `22222222` in the password machine. A recognized card should be `Custom Dragon`, a Normal Monster, DARK/Dragon, level 4, 1800/1200. Also check that an unrelated original password still works. These are *expected*, not runtime-confirmed results for the English build.

## Evidence and limitations

- Original six archive member sizes and terminal index sentinels cross-checked statically.
- Host overlay test runs through all six languages, checks ID 4661 mapping, properties, password, appended text, and rejects mismatched/invalid language pairs.
- `src/tf1_card_db_overlay.c` native integration branch compiles with `cc -std=gnu99 -Wall -Wextra -Werror` as a source syntax/ABI-structure check. This is **not** a PSPDEV PRX build.
- The full preexisting host suite was attempted but interrupted by the container execution time limit after numerous successful checks; cannot claim it passed in full.
- PSPDEV linker and PPSSPP test are **not available here**. Runtime success of this particular 4C build is not yet confirmed.
- No modifications to original ISO, EBOOT, EHP, CIP, GIM, or on-disk saves.
