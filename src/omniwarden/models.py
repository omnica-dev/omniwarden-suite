"""Data contracts. These dataclasses are the stable API surface for the Rust migration:
field names and JSON shapes must not change without a version bump (see RUST-MIGRATION.md)."""
from dataclasses import dataclass, field, asdict
@dataclass
class RiskResult: score:int; level:str; reasons:list=field(default_factory=list); required_actions:list=field(default_factory=list)
@dataclass
class Finding: tool:str; subject:str; severity:str; detail:str; recommendation:str=""
def to_dict(x): return asdict(x)
