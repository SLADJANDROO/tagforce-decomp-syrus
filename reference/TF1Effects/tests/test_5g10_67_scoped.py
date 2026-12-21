#!/usr/bin/env python3
"""5G10.67 Normal/Flip/Special observer/owner via real Lua5.4 host callbacks.
No PPSSPP or PSPDEV build claimed. Binary-sourced queue ABI proof checks.
"""
import hashlib,struct,shutil,tempfile,sys, argparse
from pathlib import Path
from test_5g10_63_end_phase import ROOT,FLAGS,SRC,run,lua_link_args
from test_5g10_50_multi import HASH
sys.path.insert(0,str(ROOT/'tools'))
from stage_cards import stage_cards
from audit_offfield_probe import parse_sections
sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_event_coverage import census

def phase_hook_relocations(blob):
    scheduler = {
        0x10AC84: 0x3A98C,
        0x10AC88: 0x405C4,
        0x10AC8C: 0x3E208,
        0x10AC90: 0x3D594,
    }
    calls = {
        0x3AAD4: (0xC0AF4, 0x00003021),
        0xCD92C: (0xD5B54, 0),
        0xCDB1C: (0xD5D50, 0),
        0xCDBAC: (0xD6580, 0),
        0xCDEAC: (0xD6A40, 0),
        0x1C61C: (0x31D18, 0x2405000C),
        0x1CB1C: (0x31D18, 0x2405000D),
        0x1CBC8: (0x31D18, 0x2405000E),
        0x2FF14: (0x31D18, 0x02023821),
    }
    sections = parse_sections(blob)
    for section, sites, relocation in (('.rel.data', scheduler, 2), ('.rel.text', calls, 4)):
        header = sections[section]
        observed = {site: [] for site in sites}
        for address, info in struct.iter_unpack('<II', blob[header[4]:header[4]+header[5]]):
            if address in observed:
                observed[address].append(info)
        assert all(entries == [relocation] for entries in observed.values()), observed
    for site, target in scheduler.items():
        assert struct.unpack_from('<I', blob, site+0x60)[0] == target
    for site, (target, delay) in calls.items():
        assert struct.unpack_from('<II', blob, site+0x60) == (0x0C000000 | target>>2, delay)
    print('PASS original PRX: four scheduler pointer and nine JAL relocations')


def phase_census_relocations(blob):
    tables = {
        0x10AC80: (0x3E094, 0x3A98C, 0x405C4, 0x3E208, 0x3D594, 0x2F334),
        0x10AB3C: (0x32920, 0x32A7C, 0x33114, 0x33B38, 0x33EF0, 0x33FF0,
                   0x348FC, 0x35858, 0x364B0, 0x36A80, 0x370D8, 0x38D6C,
                   0x39BF4, 0x3A6BC),
    }
    data = parse_sections(blob)['.rel.data']
    pointers = [(address, info) for address, info in
                struct.iter_unpack('<II', blob[data[4]:data[4]+data[5]])]
    actual = {int(site, 16): int(target, 16) for site, kind, target, *_ in census(blob)
              if kind == 'R_MIPS_32'}
    expected = {}
    for start, targets in tables.items():
        pairs = {start + 4 * index: target for index, target in enumerate(targets)}
        sentinel = start + 4 * len(targets)
        assert sorted((a, info) for a, info in pointers if start <= a <= sentinel) == [
            (address, 2) for address in pairs]
        assert struct.unpack_from('<I', blob, sentinel + 0x60) == (0,)
        expected.update(pairs)
    assert actual == expected
    print('PASS census of 20 relocated scheduler and battle callback entries')


def ritual_release_direct_callers(blob):
    sections = parse_sections(blob)
    code = sections['.text']
    reloc = sections['.rel.text']
    text = blob[code[4]:code[4]+code[5]]
    jump_relocations = {
        address for address, info in struct.iter_unpack('<II', blob[reloc[4]:reloc[4]+reloc[5]])
        if info == 4
    }
    expected = {
        0xC38D8: {0x28504: (3, 0x00003021), 0xACBAC: (3, 0x24060001)},
        0xCA898: {0xACBCC: (3, 0x02402821)},
    }
    observed = {target: {} for target in expected}
    for (word_index, (word,)) in enumerate(struct.iter_unpack('<I', text)):
        opcode = word >> 26
        target = (word & 0x03FFFFFF) << 2
        if opcode not in (2, 3) or target not in observed:
            continue
        site = code[3]+word_index*4
        assert site in jump_relocations, hex(site)
        observed[target][site] = (opcode, struct.unpack_from('<I', text, word_index*4+4)[0])
    assert observed == expected, observed
    print('PASS original PRX: Ritual release direct J/JAL caller census')


def record_commit_hook_relocations(blob):
    calls={0xCDC5C:(0xD1568,0),0xD15CC:(0xD8D2C,0),0xD69B4:(0xE0650,0xA3A20019),0xCC730:(0xE0650,0x00023602),0xCDC0C:(0xD203C,0),0xCCB7C:(0xF7588,0x00623821)}
    calls.update({
        0xCF7B8:(0xE0650,0xA7B20030),
        0xD5470:(0xE0650,0x00022EC2),
        0xD3B74:(0xE0650,0xA7B20028),
        0xE07A8:(0xE0620,0x24440030),
        0xE97D0:(0xE96C0,0x02202821),
        0xE06F8:(0xE9770,0x02002821),
        0xE06C0:(0xDFB10,0x02002821),
        0xE06E0:(0xE9118,0x02002821),
        0xE06D0:(0xDF9F4,0x02002821),
        0x45E8C:(0xCD700,0x00003821),
        0x45EC0:(0xCD700,0x00003821),
        0x46F2C:(0xCD700,0x00003821),
        0x46F7C:(0xCD700,0x00003821),
        0xBE454:(0xCD700,0x00003821),
        0xCDE4C:(0xD4CBC,0),
        0xD107C:(0xD9730,0x02002821),
        0xD1480:(0xD9730,0x02A02821),
        0xCDC4C:(0xD11FC,0),
        0xCDC6C:(0xD1660,0),
        0xC9AC0:(0xCD700,0x304701FF),
        0xC3350:(0xCD700,0x304701FF),
        0x1DBCC:(0xCA7FC,0x30440001),
        0x876A8:(0x21BE4,0x24070020),
        0x84C70:(0x219D8,0x24080020),
        0x82A34:(0x219D8,0x244503A0),
        0x82A84:(0x219D8,0x244503A0),
        0xCDDCC:(0xCBCB4,0),
        0x9BFEC:(0x49744,0xA4820000),
        0xA2C9C:(0x21BE4,0x34470001),
        0xA1934:(0x21BE4,0x24450620),
        0xACC34:(0x21BE4,0x24450120),
        0x21BB8:(0x213DC,0x00000000),
        0x48320:(0x20530,0x00000000),
        0x28530:(0xCA7FC,0x30440001),
        0x28504:(0xC38D8,0x00003021),
        0xACBAC:(0xC38D8,0x24060001),
        0xACBCC:(0xCA898,0x02402821),
        0xCE124:(0xF7650,0x24060008),
        0xD35D4:(0xE0650,0x00023602),
        0xCDCBC:(0xD1914,0),
        0xDFAE4:(0xDF934,0x27A6001C),
        0xD4E1C:(0xDFAD0,0x02202021),
        0xE0710:(0xE9ED8,0x02002821),
        0xD7084:(0xE0650,0x00022EC2),
        0xD7474:(0xE0650,0x00052EC2),
    })
    section=parse_sections(blob)['.rel.text']
    observed={site:[] for site in calls}
    for address,info in struct.iter_unpack('<II',blob[section[4]:section[4]+section[5]]):
        if address in observed:
            observed[address].append(info)
    assert all(entries==[4] for entries in observed.values()),observed
    for site,(target,delay) in calls.items():
        assert struct.unpack_from('<II',blob,site+0x60)==(0x0C000000|target>>2,delay)
    print('PASS original PRX: CMD 0x36 dispatcher, record commit, departure and token JAL relocations')

def original(path):
    blob=Path(path).read_bytes();assert hashlib.sha256(blob).hexdigest()==HASH
    phase_hook_relocations(blob)
    phase_census_relocations(blob)
    record_commit_hook_relocations(blob)
    ritual_release_direct_callers(blob)
    sig={0x1E45C:0x0C02E5FD,0x1E460:0x00022F02,0x1ED68:0x0C02E5FD,0x1ED6C:0x00022F02,
         0x200A0:0x0C012790,0x200A4:0x304501FF,
         0x20680:0x0C007CC9,0x20684:0,0x20698:0x0C008034,0x2069C:0,
         0x34870:0x0C02A7A5,0x34874:0x38450001,0x348C4:0x0C02A7A5,0x348C8:0x00002821,0x35FB0:0x0C02A7A5,0x35FB4:0x2404000D,0x36610:0x0C02A7A5,0x36614:0x2404000E,0xCDE3C:0x0C03555A,0xCDE40:0,0x1D8D0:0x0C02A7A5,0x1D8D4:0x8FA5001C,0x35800:0x0C02A7A5,0x35804:0x24040014,0xCABA0:0x0C02A7A5,0xCABA4:0x24040016,0xC9D1C:0x0C02A7A5,0xC9D20:0x2404001B,0xD2784:0x0C0381FE,0xD2788:0x24E7D8D8,0xE0878:0x0C03A3BF,0xE087C:0x02002021,0xD4C68:0x0C03A3BF,0xD4C6C:0x00000000,0xD4E1C:0x0C037EB4,0xD4E20:0x02202021,0xC29D4:0x0C02A7A5,0xC29D8:0x2404000B,0xCDC3C:0x0C0343A2,0xCDC40:0,0xCDB4C:0x0C033542,0xCDB50:0,0xCDB3C:0x0C033540,0xCDB40:0,0x39C4C:0x0C02A7A5,0x39C50:0x00002821,0xE08E4:0x0C037A13,0xE08E8:0x02003021,0xD748C:0x0C037A13,0xD7490:0x02403821,0xCF800:0x0C0381FE,0xCF804:0x00022EC2,0xCDD1C:0x0C03514D,0xCDD20:0,0xE089C:0x0C03A783,0xE08A0:0x02002821,0xDFAF8:0x0C03A783,0xC36D4:0x0C02A7A5,0xC36D8:0x32E4FFFF,0xD3BFC:0x0C0381FE,0xD3C00:0x00022EC2,0x3EC4C:0x0C00E9D8,0x3EC50:0x02002021,0x119C:0x0C00E9D8,0x11A0:0,0x3E658:0x0C00E9D8,0x3E65C:0,0xCD9BC:0x0C0356BB,0xCD9C0:0,0xCD9CC:0x0C0356BD,0xCD9D0:0,0xCDA0C:0x0C0356C5,0xCDA10:0,0xCD9DC:0x0C0356BF,0xCD9E0:0,0xCD9FC:0x0C0356C3,0xCDA00:0,0xCD9EC:0x0C0356C1,0xCD9F0:0,0xCD93C:0x0C03565D,0xCD940:0,0xD6B5C:0x0C03A96C,0xD6B60:0x02002021,0xD5768:0x0C037DB3,0xD576C:0x27A5001C,0xD5778:0x0C037D89,0xD577C:0x27A5001C,0xD4C48:0x0C037DCC,0xD4C4C:0x27A50028,0xD4C58:0x0C037D89,0xD4C5C:0x27A50028,0xE9E9C:0x0C037DCC,0xE9EA0:0x000227C2,0xE0840:0x0C037DCC,0xE0844:0x02002821,0xE0858:0x0C037DB3,0xE085C:0x02002821,0xE0868:0x0C037D89,0xE086C:0,0xD4C78:0x0C03A3E8,0xD4C7C:0x00002821,0xE088C:0x0C03A3E8,0xE0890:0x02002021,0xC2398:0x0C02A7A5,0xC239C:0x2404000C,0xD14C8:0x0C036011,0xD14CC:0x24060013,
         0xCDE1C:0x0C035B5D,0xCDE20:0,
         0xCDCCC:0x0C03417B,0xCDCD0:0,0xCDCDC:0x0C034276,0xCDCE0:0,
         0x318B8:0x0C012790,0x318BC:0x00003021,
         0x8BB20:0x0C012906,0x8BB24:0x00822025,
         0x36BAC:0x0C012790,0x36BB0:0x00003021,0x36D30:0x0C012790,0x36D34:0x00003021,
         0x36F6C:0x0C012790,0x36F70:0x00003021,
         0x211E8:0x0C02A7A5,0x211EC:0x3284FFFF,
         0x3AFC8:0x0C02A7A5,0x3AFCC:0x00002821,
         0x117C:0x0C02A7A5,0x1180:0,0x3E634:0x0C02A7A5,0x3E638:0x00002821,0x3E79C:0x0C02A7A5,0x3E7A0:0x00002821,
         0x4D200:0x0C0125D1,0x4D204:0x02202821,
         0x4E0B8:0x0C012B18,0x4E0BC:0,0x4E230:0x0C012B18,0x4E234:0,
         0xB9878:0x02402821,
         0xB9880:0x2406104C,0xB98D4:0x0C012790,
         0x49DB0:0xAE120014,0x49E8C:0x0C0196B8}
    for addr,word in sig.items():
        got=struct.unpack_from('<I',blob,addr+0x60)[0];assert got==word,(hex(addr),hex(got),hex(word))
    # Verify original Normal and Flip share B97F4; new adapters patch independent callsites.
    for off in [0x1E45C,0x1ED68]:
        assert (struct.unpack_from('<I',blob,off+0x60)[0]&0x03ffffff)<<2==0xB97F4
    # Direct queue's a2 is stored as the 0x18-byte context payload at +0x14.
    assert (sig[0xB98D4]&0x03ffffff)<<2==0x49E40
    print('PASS original PRX: independent Normal/Flip/Special hook sites, 49E40 payload copy')

def host():
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
    folder=ROOT/'examples/5G10_67_scoped_observers/cards'
    dest=ROOT/'build/5g10_67_heroes/cards'
    if dest.exists():shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for child in folder.iterdir():
        if child.is_dir():shutil.copytree(child,dest/child.name)
    valkyrion=dest/'valkyrion'
    valkyrion.mkdir()
    (valkyrion/'card.toml').write_text('schema_version = 2\nid = 5002\nmode = "vanilla_effect"\n')
    (valkyrion/'effect.lua').write_text("""return effect {
        on = {EVENT.SPECIAL_SUMMON},
        observe = {special = "self"},
        condition = function(ctx, event)
            return event.summon_method == "valkyrion" and event.card == ctx.self
        end,
        resolve = function(ctx) ctx:gain_lp(50) end,
    }""")
    burst=dest/'hero-burstinatrix/effect.lua'
    burst.write_text(burst.read_text().replace('        return (event.native_code', """
        if event.native_code == EVENT.NORMAL_SUMMON and ctx.player.lp >= 6200 and ctx.player.lp <= 6204 then
            local expected = ctx.player.lp - 6200
            return event.card ~= nil and event.card ~= ctx.self and event.card.id == 777
                and ((expected == 4 and event.tribute_count == nil) or event.tribute_count == expected)
        end
        if event.native_code == EVENT.SPECIAL_SUMMON and event.card and event.card.id == 6734 then
            return event.summon_method == "fusion" and summon_type(event, "fusion")
        end
        if event.native_code == EVENT.SPECIAL_SUMMON and event.card and event.card.id == 6344 then
            return (event.summon_method == "fusion" and summon_type(event, "fusion"))
                or (event.summon_method == "revival" and summon_type(event, "revival") and not summon_type(event, "fusion"))
                or (event.summon_method == "banished_return" and summon_type(event, "banished_return")
                    and not summon_type(event, "revival") and not summon_type(event, "fusion"))
        end
        if event.native_code == EVENT.SPECIAL_SUMMON and event.card and event.card.id == 4921 then
            return event.summon_method == "deck" and summon_type(event, "deck")
        end
        if event.native_code == EVENT.SPECIAL_SUMMON and event.card and event.card.id == 4362 then
            return event.summon_method == "ritual" and summon_type(event, "ritual")
        end
        if event.native_code == EVENT.SPECIAL_SUMMON and event.card and event.card.id == 5002 then
            return event.summon_method == "valkyrion"
        end
        return (event.native_code"""))
    avian=dest/'hero-avian/effect.lua'
    avian.write_text(avian.read_text().replace('EVENT.ATTACK_DECLARED}',
                                             'EVENT.ATTACK_DECLARED, EVENT.DAMAGE_STEP_STARTED, EVENT.BATTLE_DESTROYED, EVENT.FIELD_DEPARTURE, EVENT.SENT_TO_GRAVEYARD, EVENT.DRAW, EVENT.POSITION_CHANGED, EVENT.MONSTER_REVEALED, EVENT.BATTLE_DAMAGE, EVENT.EFFECT_DAMAGE, EVENT.LP_GAINED, EVENT.BATTLE_PHASE_END, EVENT.SPELL_TRAP_SET, EVENT.ADDED_TO_HAND, EVENT.HAND_DISCARD, EVENT.CARD_BANISHED, EVENT.RELATION_ESTABLISHED, EVENT.BATTLE_STEP, EVENT.DAMAGE_CALCULATION, EVENT.BATTLE_DAMAGE_PENDING, EVENT.DECK_SHUFFLED, EVENT.NORMAL_SUMMON_ATTEMPT, EVENT.FLIP_SUMMON_ATTEMPT, EVENT.SPECIAL_SUMMON_ATTEMPT, EVENT.CHAIN_LINK_ACCEPTED, EVENT.CHAIN_LINK_NEGATED, EVENT.CHAIN_LINK_RESOLUTION_ENDED, EVENT.MAIN_PHASE_END_EARLY, EVENT.MAIN_PHASE_END_FINAL, EVENT.DRAW_PHASE, EVENT.MONSTER_TURNED_DOWN, EVENT.MONSTER_SET, EVENT.BATTLE_REVEAL_REQUESTED, EVENT.FORCED_ACTIVATION_REQUESTED, EVENT.DIAMOND_DUDE_PROXY_REQUESTED, EVENT.CONTROL_CHANGED, EVENT.DECK_MILLED, EVENT.SPELL_TRAP_REQUEST_ADMITTED, EVENT.HAND_EFFECT_REQUEST_ADMITTED, EVENT.BATTLE_PARTICIPANT_RETURNED, EVENT.BATTLE_PARTICIPANT_BUFFERED, EVENT.ADDED_TO_DECK, EVENT.ADDED_TO_FUSION_DECK, EVENT.DECK_REORDERED, EVENT.HAND_SHUFFLED, EVENT.HAND_VISIBILITY_CHANGED, EVENT.COPIED_SPELL_RESOLUTION_ENDED, EVENT.FUSION_MATERIALS_RECORDED, EVENT.TURN_CHANGED, EVENT.BATTLE_PHASE_STARTED, EVENT.MAIN_PHASE_1_STARTED, EVENT.MAIN_PHASE_2_STARTED, EVENT.END_PHASE_STARTED, EVENT.DRAW_PHASE_STARTED, EVENT.STANDBY_PHASE_STARTED, EVENT.BATTLE_PHASE_SKIPPED, EVENT.ATTACK_NEGATED, EVENT.DESTRUCTION_REQUESTED, EVENT.SPELL_TRAP_ACTIVATED, EVENT.SPELL_TRAP_EFFECT_ACTIVATED}').replace('    resolve =', """
    condition = function(ctx, event)
        local lp = ctx.player.lp
        if event.native_code == EVENT.NORMAL_SUMMON then
            if lp >= 6100 and lp <= 6103 then
                return event.tribute_count == lp - 6100 and event.card == ctx.self
            end
            if lp == 6104 then return event.tribute_count == nil end
        end
        if event.native_code == EVENT.FUSION_MATERIALS_RECORDED then
            return event.type == "fusion_materials_recorded" and event.player == 1
                and event.material_count == 3 and event.card == nil
        end
        if event.native_code == EVENT.COPIED_SPELL_RESOLUTION_ENDED then
            return event.type == "copied_spell_resolution_ended" and event.player == 1
                and event.card ~= nil and event.card.id == 6206 and event.copied_spell_id == 4844
        end
        if event.native_code == EVENT.ADDED_TO_HAND and ctx.player.lp >= 16600 and ctx.player.lp <= 16624 then
            local lp = ctx.player.lp
            local source = ({[16600]="monster",[16601]="spell_trap",[16607]="monster",[16608]="spell_trap",
                             [16618]="monster",[16619]="spell_trap"})[lp]
            local zone = lp >= 16603 and lp <= 16606 and lp - 16591 or nil
            if lp >= 16610 and lp <= 16617 then zone = 12 + (lp - 16610) % 4 end
            if lp == 16620 then zone = 15 end
            local source_player = (source or zone) and (lp >= 16607 and lp <= 16617 and 1 or lp % 2) or nil
            local buffer = (lp == 16622 or lp == 16623) and true or nil
            if buffer then source_player = 1 end
            return event.from_battle_buffer == buffer and event.source_field_zone == source
                and event.source_zone == zone and event.player == 1
                and event.source_player == source_player
                and ((ctx.player.index == 0 and event.card == nil)
                     or (ctx.player.index == 1 and event.card and event.card.id == 6310))
        end
        if event.native_code == EVENT.HAND_DISCARD and not event.banishment_scheduled then
            return false
        end
        if event.native_code == EVENT.CARD_BANISHED and event.face_up then
            return event.player == 1 and event.card ~= nil and event.card.id == 6310
        end
        if event.native_code == EVENT.SPELL_TRAP_SET and ctx.player.lp >= 17000 then
            local matching = ctx.player.lp % 50 == 1
            return event.player == 1 and event.source_zone == (matching and 14 or nil)
                and event.source_player == (matching and 0 or nil)
                and ((ctx.player.index == 0 and event.card == nil)
                     or (ctx.player.index == 1 and event.card and event.card.id == 6310))
        end
        if event.native_code == EVENT.SPELL_TRAP_SET or event.native_code == EVENT.ADDED_TO_HAND or event.native_code == EVENT.HAND_DISCARD or event.native_code == EVENT.CARD_BANISHED then
            return event.player == 1 and (event.card == nil or event.card.id == 6310)
        end
        if event.native_code == EVENT.RELATION_ESTABLISHED then
            local expected = ctx.player.lp >= (ctx.player.index == 0 and 6400 or 5700) and 11 or 10
            return event.relation_class == expected and event.source.id == 6310
                and event.card.id == 6310 and event.source ~= event.card
        end
        if event.native_code == EVENT.CHAIN_LINK_RESOLUTION_ENDED then
            return event.type == "chain_link_resolution_ended" and event.player == 1
                and event.card ~= nil and (event.card.id == 6310 or event.card.id == 0x1567) and event.card ~= ctx.self
        end
        if event.native_code == EVENT.CHAIN_LINK_NEGATED then
            return event.type == "chain_link_negated" and event.player == 1
                and event.card ~= nil and event.card.id == 6310 and event.card ~= ctx.self
        end
        if event.native_code == EVENT.CHAIN_LINK_ACCEPTED or event.native_code == EVENT.SPELL_TRAP_ACTIVATED
            or event.native_code == EVENT.SPELL_TRAP_EFFECT_ACTIVATED then
            local expected = event.native_code == EVENT.CHAIN_LINK_ACCEPTED and "chain_link_accepted" or
                (event.native_code == EVENT.SPELL_TRAP_ACTIVATED and "spell_trap_activated" or "spell_trap_effect_activated")
            if event.type ~= expected or event.player ~= 1
                or event.card == nil or event.card == ctx.self then return false end
            if event.card.id == 4844 then return event.card_category == "spell" end
            if event.card.id == 5799 then return event.card_category == "trap" end
            return event.card.id == 6310 and event.card_category == nil
        end
        if event.type == "summon_attempt" then
            return event.player == 1 and event.card ~= nil and event.card ~= ctx.self
        end
        if event.native_code == EVENT.DECK_SHUFFLED then
            return event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.ATTACK_NEGATED then
            return event.type == "attack_negated" and event.player == 1 and event.card ~= nil
        end
        if event.native_code == EVENT.BATTLE_PARTICIPANT_BUFFERED then
            return event.type == "battle_participant_buffered" and event.player == 1
                and ((not event.face_up and ctx.player.index == 0 and event.card == nil)
                    or ((event.face_up or ctx.player.index == 1)
                        and event.card ~= nil and event.card.id == 6310))
        end
        if event.native_code == EVENT.BATTLE_PARTICIPANT_RETURNED then
            return event.type == "battle_participant_returned" and event.player == 1
                and event.card ~= nil
                and ((event.card.id == 6310 and event.previous_player == 1)
                    or (event.card.id == 6311 and event.previous_player == 0))
        end
        if event.native_code == EVENT.HAND_EFFECT_REQUEST_ADMITTED then
            return event.type == "hand_effect_request_admitted" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.SPELL_TRAP_REQUEST_ADMITTED then
            return event.type == "spell_trap_request_admitted" and event.player == 1
                and ((ctx.player.index == 1 and event.card and event.card.id == 5799)
                    or (ctx.player.index == 0 and event.card == nil))
        end
        if event.native_code == EVENT.DECK_MILLED then
            return event.type == "deck_milled" and event.player == 1
                and event.card ~= nil and event.card.id == 6310
        end
        if event.native_code == EVENT.CONTROL_CHANGED then
            return event.type == "control_changed" and event.previous_player ~= event.player and event.card ~= nil and event.card.id == 6310
        end
        if event.native_code == EVENT.DIAMOND_DUDE_PROXY_REQUESTED then
            return event.type == "diamond_dude_proxy_requested" and event.player == 1
                and event.card ~= nil and event.card.id == 0x1567
        end
        if event.native_code == EVENT.FORCED_ACTIVATION_REQUESTED then
            return event.type == "forced_activation_requested" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.BATTLE_REVEAL_REQUESTED then
            return event.type == "battle_reveal_requested" and event.player == 1
                and event.card ~= nil and event.card ~= ctx.self
        end
        if event.native_code == EVENT.MONSTER_SET then
            return event.type == "monster_set" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.MONSTER_TURNED_DOWN then
            return event.type == "monster_turned_down" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.MAIN_PHASE_1_STARTED or event.native_code == EVENT.MAIN_PHASE_2_STARTED then
            local expected = event.native_code == EVENT.MAIN_PHASE_1_STARTED and "main_phase_1_started" or "main_phase_2_started"
            return event.type == expected and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.DRAW_PHASE_STARTED or event.native_code == EVENT.STANDBY_PHASE_STARTED then
            local expected = event.native_code == EVENT.DRAW_PHASE_STARTED and "draw_phase_started" or "standby_phase_started"
            return event.type == expected and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.END_PHASE_STARTED then
            return event.type == "end_phase_started" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.BATTLE_PHASE_SKIPPED then
            return event.type == "battle_phase_skipped" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.BATTLE_PHASE_STARTED then
            return event.type == "battle_phase_started" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.TURN_CHANGED then
            return event.type == "turn_changed" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.HAND_VISIBILITY_CHANGED then
            return event.type == "hand_visibility_changed" and event.player == 1
                and type(event.visible) == "boolean" and event.card == nil
        end
        if event.native_code == EVENT.HAND_SHUFFLED then
            return event.type == "hand_shuffled" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.DECK_REORDERED then
            return event.type == "deck_reordered" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.ADDED_TO_DECK or event.native_code == EVENT.ADDED_TO_FUSION_DECK then
            local expected = event.native_code == EVENT.ADDED_TO_DECK and "added_to_deck" or "added_to_fusion_deck"
            return event.type == expected and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.DRAW_PHASE then
            return event.type == "draw_phase" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.MAIN_PHASE_END_FINAL then
            return event.type == "main_phase_end_final" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.MAIN_PHASE_END_EARLY then
            return event.type == "main_phase_end_early" and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.BATTLE_PHASE_END then
            return event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.BATTLE_DAMAGE or event.native_code == EVENT.EFFECT_DAMAGE or event.native_code == EVENT.LP_GAINED or event.native_code == EVENT.BATTLE_DAMAGE_PENDING then
            return event.amount == 250 and event.player == 1 and event.card == nil
        end
        if event.native_code == EVENT.POSITION_CHANGED then
            if event.card == nil then
                return event.player == 1 and event.previous_position == nil and event.position == nil
            end
            return event.card.id == 6310 and event.card ~= ctx.self and (
                (event.previous_position == "attack" and event.position == "defense") or
                (event.previous_position == "defense" and event.position == "attack"))
        end
        if (event.native_code == EVENT.DRAW or event.native_code == EVENT.MONSTER_REVEALED) and event.card == nil then
            return event.player == 0 or event.player == 1
        end
        if event.native_code == EVENT.DESTRUCTION_REQUESTED then
            return event.type == "destruction_requested" and event.destruction_marked
                and event.destination_zone == 14 and event.card.id == 6310 and event.card ~= ctx.self
        end
        if event.native_code == EVENT.FIELD_DEPARTURE then
            if event.card == nil then
                return event.player == 1 and event.destination_zone == 14 and event.destruction_marked
            end
            return (event.destination_zone == 14 or event.destination_zone == 15) and event.destruction_marked and event.card.id == 6310 and event.card ~= ctx.self
        end
        if event.native_code == EVENT.ATTACK_DECLARED or event.native_code == EVENT.DAMAGE_STEP_STARTED
            or event.native_code == EVENT.BATTLE_DESTROYED
            or event.native_code == EVENT.SENT_TO_GRAVEYARD or event.native_code == EVENT.DRAW
            or event.native_code == EVENT.POSITION_CHANGED or event.native_code == EVENT.MONSTER_REVEALED or event.native_code == EVENT.BATTLE_STEP or event.native_code == EVENT.DAMAGE_CALCULATION then
            return event.card ~= nil and event.card.id == 6310 and event.card ~= ctx.self
        end
        return true
    end,
    resolve ="""))
    inc,libs=lua_link_args()
    flags=FLAGS+['-DTF1_VANILLA_HERO_BATCH','-DTF1_NATIVE_STANDBY_TRIGGER',
                 '-DTF1_NATIVE_END_PHASE_TRIGGER','-DTF1_NATIVE_BATTLE_SUBSCRIPTIONS',
                 '-DTF1_NATIVE_NORMAL_OTHER']
    with tempfile.TemporaryDirectory(prefix='tf1-5g1065-') as td:
        run(['cc',*flags,'-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION',
             '-DTF1_LUA_R5_LUA_BRIDGE',*inc,
             'src/tf1_card_manifest.c','src/tf1_lua_engine.c','src/tf1_lua_native.c',
             'src/tf1_normal_observe.c',*SRC,
             'src/tf1_standby_trigger_probe.c','src/tf1_end_phase_trigger_probe.c',
             'tests/test_5g10_67_scoped_lua.c',*libs,'-lm','-no-pie','-o',td+'/lua'])
        run([td+'/lua'])
    with tempfile.TemporaryDirectory(prefix='tf1-5g1065-stage-') as td:
        staged=stage_cards(ROOT,Path(td)/'cards',True,True,True,False,False,False,False,False,True)
        assert len(staged)==7
        assert {6310,6311,6312,6313,6478}.issubset(x[0] for x in staged)
        assert 6653 not in [x[0] for x in staged]
    print('PASS 5G10.67 scoped: host C/Lua callbacks, different serial same ID, native queue simulation, 5 HERO staging')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original');args=ap.parse_args()
    if args.original:original(args.original)
    host()
