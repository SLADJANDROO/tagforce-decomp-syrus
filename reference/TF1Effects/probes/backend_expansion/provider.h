#ifndef TF1_MIXED_MONSTERS_PROVIDER_H
#define TF1_MIXED_MONSTERS_PROVIDER_H
#include "tf1_secondary_registry.h"
extern const Tf1SecondaryOverride mixed_monster_policies[2];
#include "tf1_relations.h"
int backend_find_counter_donor(int actor,const Tf1FieldIdentity *excluded,Tf1FieldIdentity *out);
#endif
