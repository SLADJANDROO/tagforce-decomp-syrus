#ifndef TF1_FIELD_ROLES_H
#define TF1_FIELD_ROLES_H
#include "tf1_api.h"
/* Ordered heterogeneous FIELD roles, max5. Fresh context, no costs adding
 * CardRefs/operands. Native refs retain physical identity. Each role supplies
 * its own current legality predicate, also used explicitly on resolution.
 * Predicates should be independent of later roles; this is not a general
 * relational constraint solver. No automatic undo of paid costs. */
typedef int (*Tf1FieldRoleGate)(Tf1EffectContext *,int,int);
typedef struct Tf1FieldRolePlan {unsigned count;Tf1FieldRoleGate role[5];} Tf1FieldRolePlan;
int tf1_field_roles_available(const Tf1FieldRolePlan *,Tf1EffectContext *);
int tf1_field_role_accept(const Tf1FieldRolePlan *,Tf1EffectContext *,int,int);
/* Native selection status:0 pending,1 complete,-1 malformed/unavailable. */
int tf1_select_field_roles(const Tf1FieldRolePlan *,Tf1EffectContext *,Tf1EffectContext *);
Tf1Status tf1_get_field_role(const Tf1FieldRolePlan *,Tf1EffectContext *,unsigned,Tf1Target *);
#endif
