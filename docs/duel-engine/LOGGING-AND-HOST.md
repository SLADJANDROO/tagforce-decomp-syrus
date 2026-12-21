# Duel engine observability and PC host integration

Revision 1.1.0 · 2026-12-21 · Engineering proposal

LG requirements apply to new work. ADR-01 proposes a transport for evaluation. This document supplies no runtime implementation or evidence of live compatibility.

## LG-01 Ownership

The C core returns typed outcomes. Inject a diagnostic sink with an opaque context at session creation. The host timestamps and serializes each finding once. Callbacks copy bounded fields and cannot reenter the duel.

Use spans for catalog loads, duels and requests. Carry the opaque duel and request IDs across the bridge explicitly. Avoid logging every function entry, frame or rule query. Never derive decisions from subscriber configuration, timing, log order or successful writes.

## LG-02 Severity and routing

| Level | Decision | Example |
|---|---|---|
| ERROR | Current operation cannot safely continue | Session invariant failed |
| WARN | A defined recovery preserves a valid state | Invalid optional animation skipped |
| INFO | State transition useful to an operator | Bindings selected, catalog summary, duel ended |
| DEBUG | Bounded explanation of a decision | Capability negotiation outcome |
| TRACE | Opt-in investigation of a narrow subsystem | Recalculation pass count |

Default to INFO. Allow target-specific filters such as duel_bridge=debug. Use stderr for human diagnostics and UTF-8 JSON Lines for files. In the web build use a bounded console sink and explicit local export. Keep logs under the user state directory, outside card discovery. Proposed defaults are 5 files of 4 MiB each, 4096 queued events and 8 KiB per encoded record. Rotate before crossing the limit. Use a single writer per file. Cap fields before serialization and replace oversized records with a valid summary.

## LG-03 Event contract

Each record requires schema (integer major), ts (UTC RFC 3339), level, target, code, message and action. The last five are strings. Codes are stable identifiers. Write short English messages and concrete recovery actions. Consumers branch on code. Add optional fields compatibly and increment the major for changed meaning or required fields. Ignore unknown optional keys.

Include duel_id for duel events, request_id for requests and revision for observations of committed state. IDs are opaque strings. Revision is a nonnegative integer. Use seq only to reference an existing replay event. Never allocate simulation IDs for logging.

```json
{"schema":1,"ts":"2026-12-21T14:00:00Z","level":"WARN","target":"duel_catalog","code":"CONTENT_MEDIA_INVALID","message":"Attack video could not be decoded.","action":"use_default_animation","package":"example.beacon","field":"attack"}
```

| Code | Level | Required handling |
|---|---|---|
| CONTENT_MEDIA_INVALID | WARN | Use default presentation |
| CONTENT_RULE_INVALID | WARN | Quarantine definition and explain the invalid field in the catalog report |
| BINDING_INCOMPATIBLE | WARN | Before start, reject incompatible bindings |
| SHADOW_DIVERGED | WARN | Preserve masked first difference and keep C authoritative |
| SESSION_INVARIANT_FAILED | ERROR | Freeze authoritative session and offer verified recovery |
| LOG_DROPPED | WARN | Publish accumulated count when output recovers |

## LG-04 Information boundaries

Allowlist fields per event before formatting, including inherited span fields. Package and field names are restricted to offline catalog validation. In a duel omit hidden identities, private hands, deck order, RNG seeds, raw snapshots, script text, absolute paths and arbitrary exception strings at every level. Treat Lua strings as untrusted. Map failures to codes and bounded numeric line numbers. Escape control characters through the serializer. Keep sensitive replay capture separate, explicitly enabled and local. Never attach it to a public report automatically.

## LG-05 Failure semantics

Maintain a structured validation result for every rejected definition and controlled fault independently of log delivery. Rate-limit repeats by code and subsystem per session, retain the first occurrence and summarize counts at close. Never block the simulation on the writer. On saturation discard low priorities first, count losses and expose a degraded indicator outside the queue. On disk failure disable that sink, attempt a bounded stderr notice and continue. Avoid recursive logging. Allow a bounded shutdown flush. A required replay write failure invalidates the evidence run even if gameplay continues.

## LG-06 Acceptance tests

| ID | Stimulus | Required observation |
|---|---|---|
| L1 | Invalid media and malformed rule in distinct packages | Two structured findings, one fallback, one quarantine |
| L2 | Inject hidden identity and newline into a Lua error and parent span | No secret in any sink, one parseable row per event |
| L3 | Fill queue, deny disk writes and restore output | No hang, visible loss count, no recursive storm |
| L4 | Repeat a seeded duel with logging off, INFO and TRACE | Identical legal actions, decisions, RNG cursor and state hashes |
| L5 | Cross rotation size and emit an oversized event | Bounded retention and valid JSON on every complete line |
| L6 | Send an unknown optional field and incompatible major | Ignore the field and explicitly reject unsupported schema |

Map every new production function to executable tests under QA-10 in C-ENGINEERING-STANDARD.md. Capture events in memory with a test sink and injected clock. Assert typed fields and recovery outcomes. These cases are planned.

## ADR-01 · In-process integration

See MIGRATION-STRATEGY.md. Failure during resolution never selects another provider.
