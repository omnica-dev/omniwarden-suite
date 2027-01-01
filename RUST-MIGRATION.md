# Python -> Rust Migration Plan
Iterate in Python now; migrate hot/stable paths to Rust once workflows are proven with pilots.
Crate boundaries (1:1 with Python modules):
- omniwarden-core (db, audit, approvals, auth, models) -> sqlx/rusqlite, argon2, serde
- omniwarden-promptshield (FIRST: hot path, embeddable filter library, WASM option)
- omniwarden-logwatch (bot_watch + shadow_ai log parsing; SECOND: throughput)
- omniwarden-verify, -patchwatch, -vendor, -doctriage, -resetguard, -drill, -playbook (workflow crates, migrate last; logic is CRUD + rules)
- omniwarden-server (axum) replaces web.py; omniwarden-cli (clap) replaces cli.py
Contract stability rules: JSON field names in models.py/API do not change without a major version; SQLite schema migrations are additive; approval/audit semantics (separation of duties, append-only logs) are invariant; Python and Rust must pass the same golden test fixtures before cutover. Strangler pattern: Rust PromptShield behind the same HTTP API first, Python keeps the rest, then log analysis, then core.
