# Live field face filters — HOST TESTED, LIVE FILTER PENDING

Visibility belongs to a particular live instance, not to CARD_Prop or a Card ID.
The original CMD35 handler toggles the halfword at instance+8 and differentiates
reveal and face-down cleanup paths. The read-only getter supports all 11 field
positions and returns UNKNOWN for unbound engine, invalid coordinates, empty
positions or an unexpected state value. No runtime state is written.

Existing TF1_CARD_TARGETS_FIELD / TF1_SPELL_TARGETS_FIELD remain unrestricted
with respect to face state (ANY=0 default). To restrict a declaration:

```c
TF1_CARD_TARGETS_FIELD_STATE(targets, condition_is_targetable_monster,
    NULL, NULL, TF1_FIELD_FACE_UP);
```

Use TF1_FIELD_FACE_DOWN for covered cards, or TF1_FIELD_FACE_ANY for either.
The native legality gate still runs first. Property filters and predicates
still apply in addition to the face requirement. UNKNOWN is rejected for a
restricted declaration. An invalid filter value is rejected by feasibility,
selection and candidate acceptance. Physical-target revalidation re-applies the
current candidate callback, so a changed face requirement can invalidate the
selected target at resolution.

`get_field_face_state(player, position)` is also available for authored conditions.
This does not define effect legality by itself or synthesize battle/chain windows.
The current installed +500/+500 probe intentionally retains ANY, matching the
user's successful face-down test. No plugin replacement was performed for this
new filter. Data anchors: research/field_face_state_abi.json.
