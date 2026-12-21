/* 5G6.1: read-only field snapshot bridge. Native calls stay on the duel thread. */
#include "tf1_lua_native.h"
#ifdef TF1_LUA_FIELD_QUERY
#include "tf1_field_algorithms.h"
#include "tf1_state.h"
#include "tf1_api.h"
#include <string.h>

int tf1_lua_collect_monster_snapshot(Tf1EffectContext *ctx, Tf1LuaRuntimeSnapshot *out) {
    Tf1FieldIdentity found[TF1_LUA_MONSTER_SNAPSHOT_MAX];
    Tf1MonsterQuery query;
    Tf1LuaMonsterSnapshot staged[TF1_LUA_MONSTER_SNAPSHOT_MAX];
    unsigned count=0, i;
    if (!ctx || !out) return 0;
    memset(&query, 0, sizeof(query));
    query.sides=3u; /* self + opponent, player order handled by SDK */
    query.face=-1;  /* includes facedown occupants, but not their identity */
    query.battle=-1;
    if (tf1_collect_monsters(ctx, &query, found, &count)!=TF1_STATUS_OK
        || count>TF1_LUA_MONSTER_SNAPSHOT_MAX) return 0;
    memset(staged, 0, sizeof(staged));
    for (i=0;i<count;++i) {
        Tf1LuaMonsterSnapshot *m=&staged[i];
        Tf1EffectiveMonsterState live;
        Tf1FaceState face;
        if (found[i].player>1 || found[i].position>=5) return 0;
        /* Never publish a stale occupant, including its hidden identity. */
        if (tf1_revalidate_field_identity(&found[i])!=TF1_STATUS_OK) return 0;
        face=get_field_face_state(found[i].player,found[i].position);
        if (face!=TF1_FACE_STATE_UP && face!=TF1_FACE_STATE_DOWN) return 0;
        m->serial=found[i].serial; /* private reference for native candidate filter */
        m->player=found[i].player;
        m->position=found[i].position;
        m->face_up=(face==TF1_FACE_STATE_UP);
        if (!m->face_up) continue; /* no ID, ATK, DEF, type or level leakage */
        m->id=found[i].card_id;
        m->base_atk=get_card_base_atk(m->id);
        m->base_def=get_card_base_def(m->id);
        if (tf1_read_effective_monster_state(&found[i],&live)==TF1_STATUS_OK) {
            m->available=1;
            m->atk=live.attack;
            m->def=live.defense;
            m->level=live.level;
            m->type=live.type;
            m->attribute=live.attribute;
        }
        /* A position can be changed by a native effect during a getter. */
        if (tf1_revalidate_field_identity(&found[i])!=TF1_STATUS_OK ||
            get_field_face_state(found[i].player,found[i].position)!=TF1_FACE_STATE_UP) return 0;
    }
    /* Recheck ALL identities after the last native getter, not only each one
     * immediately after its own getter. A position changed mid-scan is stale. */
    for (i=0;i<count;++i) {
        Tf1FaceState face= get_field_face_state(found[i].player,found[i].position);
        if (tf1_revalidate_field_identity(&found[i])!=TF1_STATUS_OK ||
            (face==TF1_FACE_STATE_UP)!=(staged[i].face_up!=0) ||
            (face!=TF1_FACE_STATE_UP && face!=TF1_FACE_STATE_DOWN)) return 0;
    }
    /* Commit only a fully captured snapshot: no partial result on failure. */
    out->monster_count=(uint8_t)count;
    memcpy(out->monsters,staged,sizeof(staged));
    return 1;
}
#endif
