#!/usr/bin/env python3
"""Native procedure descriptor, registry and exact phase forwarding; host-only."""
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from audit_all_card_registrations import inventory
with tempfile.TemporaryDirectory(prefix="tf1-lua-offfield-") as temporary:
    work=Path(temporary);(work/"build").mkdir()
    (work/"tf1_cards.inc").write_text("")
    groups=[]
    for row in inventory(ROOT/"research/effect_map_tf1_eu.csv"):
        if row["kind"]!="UNKNOWN" and len(row["main_groups"])==1:
            groups.append((int(row["card_id"]),int(row["main_groups"][0])))
    (work/"tf1_lua_original_groups.inc").write_text("".join("{%du,%du},\n"%entry for entry in sorted(groups)))
    binary=str(work/"offfield")
    command=["cc","-std=gnu99","-O0","-g","-Wall","-Wextra","-Werror","-fno-pie","-no-pie","-pthread","-ffunction-sections","-fdata-sections","-Wl,--gc-sections",
             "-DTF1_HOST_TEST","-DTF1_LUA_MINIMAL_TEST","-DTF1_LUA_NATIVE_V2","-DTF1_DYNAMIC_CARDS",
             "-DTF1_LUA_RUNTIME_CTX","-DTF1_LUA_COST_V1","-DTF1_LUA_FIELD_QUERY","-DTF1_LUA_NATIVE_SELECTION",
             "-I"+temporary,"-Iinclude","-Itests/host_psp","-Ivendor/lua54",
             "src/tf1_lua_engine.c","src/tf1_lua_native.c","src/tf1_registry.c","src/tf1_extended_tools.c",
             "tests/test_lua_mass_spells_traps.c"]
    names="lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib".split()
    command += [str(ROOT/"vendor/lua54"/(name+".c")) for name in names]+["-lm","-o",binary]
    subprocess.run(command,cwd=ROOT,check=True,timeout=150)
    subprocess.run([binary],cwd=work,check=True,timeout=90)
