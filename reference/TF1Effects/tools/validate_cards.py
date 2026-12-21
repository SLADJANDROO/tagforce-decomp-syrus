#!/usr/bin/env python3
"""Host-only prototype validation of proposed TF1Effects card.toml revision 2.

NOT a PSP parser, does not check vanilla CARD_IntID occupancy, does not load
PRX, and does not mean a Fusion/Effect/Summon procedure works in-game.
"""
import argparse
import re
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:
    sys.exit("Python 3.11+ required (tomllib).")

TAGS = {
    "remove_from_play", "destroy_spell_trap", "destroy_monster",
    "deck_destruction", "hand_destruction", "lv_monster", "toon",
    "spirit", "union", "fusion_material", "token", "flip",
    "change_position", "take_control", "negate_effect", "attribute",
    "type", "return_card", "draw", "search_deck", "recover_from_graveyard",
    "change_atk_def", "pierce", "indestructible", "restrict_attack",
    "direct_attack", "multiple_attack", "damage_lp", "lp_recovery",
    "spell_counter", "gamble", "special_summon", "no_normal_summon",
    "game_original",
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def integer(value, name, lo, hi):
    require(type(value) is int and lo <= value <= hi, f"{name}: expected integer {lo}..{hi}")


def validate(d):
    require(isinstance(d, dict), "expected TOML table")
    require(set(d) <= {"schema_version", "id", "name", "description", "password", "restriction", "tags", "properties", "fusion", "ritual", "locales", "archetypes"}, "unknown top-level keys")
    integer(d.get("schema_version"), "schema_version", 2, 2)
    integer(d.get("id"), "id", 4007, 6957)
    for field in ("name", "description"):
        require(isinstance(d.get(field), str) and bool(d[field]), f"{field}: required nonempty string")
    require(len(d["name"].encode("utf-8")) < 128, "name too long")
    require(len(d["description"].encode("utf-8")) < 2048, "description too long")
    pwd = d.get("password")
    require(isinstance(pwd, str) and re.fullmatch(r"[0-9]{8}", pwd) is not None,
            "password must be a quoted 8-digit string")
    require(d.get("restriction", "unlimited") in {"unlimited", "limited", "semi_limited", "forbidden"},
            "restriction: unsupported")
    tags = d.get("tags", [])
    require(isinstance(tags, list) and all(isinstance(t, str) and t in TAGS for t in tags)
            and len(tags) == len(set(tags)), "unknown/duplicate tags")
    archetypes = d.get("archetypes", [])
    require(isinstance(archetypes, list) and len(archetypes) <= 8,
            "archetypes: expected array with at most 8 items")
    for name in archetypes:
        require(isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9_]{0,62}", name)
                and not name.endswith("_"), "archetype: expected canonical snake_case string <=63 bytes")
    require(len(archetypes) == len(set(archetypes)), "archetypes: duplicate name")
    p = d.get("properties")
    require(isinstance(p, dict), "missing [properties]")
    valid_keys = {"kind", "attribute", "type", "level", "icon", "rarity", "atk", "def"}
    require(set(p) <= valid_keys, "unknown [properties] key")
    kinds = {"normal": 0, "effect": 1, "fusion": 2, "fusion_effect": 3,
             "ritual": 4, "ritual_effect": 5, "toon": 6, "spirit": 7,
             "union": 8, "token": 9, "spell": 13, "trap": 14}
    attrs = ("none", "light", "dark", "water", "fire", "earth", "wind", "divine", "spell", "trap")
    types = ("none", "dragon", "zombie", "fiend", "pyro", "sea_serpent", "rock",
             "machine", "fish", "dinosaur", "insect", "beast", "beast_warrior", "plant",
             "aqua", "warrior", "winged_beast", "fairy", "spellcaster", "thunder",
             "reptile", "divine_beast", "spell", "trap", "ticket")
    icons = ("normal", "counter", "field", "equip", "continuous", "quick_play", "ritual")
    require(isinstance(p.get("kind"), str) and p["kind"] in kinds, "unknown kind")
    is_monster = kinds[p["kind"]] < 10
    if is_monster:
        required = {"kind", "attribute", "type", "level", "atk", "def"}
        require(required <= set(p), "monster requires kind, attribute, type, level, atk, def")
    else:
        require(not (set(p) & {"attribute", "type", "level", "atk", "def"}),
                "spell/trap must not specify monster-only properties")
    for field, values in (("attribute", attrs), ("type", types), ("icon", icons)):
        if field in p:
            require(isinstance(p[field], str) and p[field] in values, f"{field}: unsupported symbolic name")
    for k, lo, hi in (("level", 0, 15), ("rarity", 0, 7)):
        if k in p:
            integer(p[k], k, lo, hi)
    for k in ("atk", "def"):
        if k in p:
            integer(p[k], k, -1, 5100)
            require(p[k] == -1 or p[k] % 10 == 0,
                    f"{k}: must be multiple of ten or -1")
    recipes = d.get("fusion", {}).get("recipes", [])
    require(isinstance(recipes, list), "fusion.recipes must be an array")
    require(not recipes or p["kind"] in {"fusion", "fusion_effect"}, "fusion recipes require kind=2 or kind=3")
    for i, r in enumerate(recipes):
        require(isinstance(r, dict) and set(r) == {"materials"}, f"fusion recipe {i}: only materials supported")
        mat = r["materials"]
        require(isinstance(mat, list) and len(mat) in {2, 3}, f"fusion recipe {i}: need two/three selectors")
        for m in mat:
            if isinstance(m, str):
                require(m.startswith("type:") and m[5:] in types[1:21],
                        "fusion material: unsupported selector (archetype materials require runtime support)")
            else:
                integer(m, "fusion material card ID", 21, 8191)
    rituals = d.get("ritual", {}).get("recipes", [])
    require(isinstance(rituals, list), "ritual.recipes must be an array")
    require(not rituals or p["kind"] in {"ritual", "ritual_effect"}, "ritual recipes require kind=4 or kind=5")
    for i, r in enumerate(rituals):
        require(isinstance(r, dict) and set(r) == {"spell", "required_level"}, f"ritual recipe {i}: wrong keys")
        integer(r["spell"], "ritual spell", 1, 8191)
        integer(r["required_level"], "required_level", 0, 63)
        require(r["required_level"] == p["level"], "ritual required_level must match card level in 4V")
    # Gameplay logic and summon procedures are in effect.prx, not in TOML.
    require("effect_groups" not in d and "summons" not in d,
            "effect_groups and summons are obsolete TOML declarations; use effect.prx")
    return pwd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cards", type=Path, help="directory containing card.toml subfolders (names are not IDs)")
    args = parser.parse_args()
    require(args.cards.is_dir(), "cards directory does not exist")
    seen_pwd = {}
    seen_id = {}
    count = 0
    for folder in sorted(args.cards.iterdir(), key=lambda p: p.name):
        if not folder.is_dir():
            continue
        require(re.fullmatch(r"[A-Za-z0-9_-]{1,63}", folder.name) is not None, f"unsupported folder name {folder.name}")
        path = folder / "card.toml"
        if not path.is_file():
            continue  # script-only legacy vanilla override
        require(path.stat().st_size <= 8192, f"metadata too large: {path}")
        with path.open("rb") as f:
            data = tomllib.load(f)
        cid = data.get('id')
        integer(cid, "id", 4007, 6957)
        if folder.name.isdecimal():
            require(str(cid)==folder.name, f"numeric legacy folder ID differs from card.toml: {folder.name}")
        require(cid not in seen_id, f"duplicate ID {cid} ({seen_id.get(cid)} and {folder.name})")
        seen_id[cid] = folder.name
        if data.get('mode') == 'vanilla_effect':
            require(set(data)=={'schema_version','id','mode'}, 'vanilla-effect mode only supports schema_version, id, mode')
            require(data['schema_version']==2, 'invalid vanilla-effect schema_version')
            require((folder/'effect.lua').is_file(), 'vanilla-effect mode needs effect.lua')
            print(f"PASS  vanilla effect-only {folder.name} (ID {cid})")
        else:
            pwd=validate(data)
            require(pwd not in seen_pwd, f"duplicate password {pwd} ({seen_pwd.get(pwd)} and {folder.name})")
            seen_pwd[pwd] = folder.name
            print(f"PASS  new card {folder.name} (ID {cid}: {data['name']})")
        count += 1
    require(count > 0, "no card.toml files found")
    print(f"PASS  {count} card.toml files — HOST schema check only; native occupancy/PRX/runtime NOT tested")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, tomllib.TOMLDecodeError) as exc:
        sys.exit(f"FAIL  {exc}")
