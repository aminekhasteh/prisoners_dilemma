"""Central path definitions for the prisoners_dilemma repository.

All paths resolve relative to the repository root so scripts work identically
from any working directory and across machines (MacBook Pro, boo-big, boo-smol).
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = REPO_ROOT / "scripts"
DATA = REPO_ROOT / "data"
RESULTS = REPO_ROOT / "results"
PLOTS = REPO_ROOT / "plots"

# Committed small inputs by article
DATA_ART1_195 = DATA / "article1_how_nice_game_theory" / "v2_195"
DATA_ART1_272 = DATA / "article1_how_nice_game_theory" / "knight_272"
DATA_ART2 = DATA / "article2_ai_agents_going_rogue"
DATA_ART3 = DATA / "article3_newer_llms"
DATA_ART4 = DATA / "article4_agent_logs"
DATA_ELICIT = DATA / "elicitation"

# Committed analysis results by article
RES_ART1_195 = RESULTS / "article1_how_nice_game_theory" / "v2_195"
RES_ART1_272 = RESULTS / "article1_how_nice_game_theory" / "knight_272"
RES_ART2 = RESULTS / "article2_ai_agents_going_rogue"
RES_ART3 = RESULTS / "article3_newer_llms"
RES_ART4 = RESULTS / "article4_agent_logs"

# Rendered figures by article
PLOTS_ART1 = PLOTS / "article1_how_nice_game_theory"
PLOTS_ART2 = PLOTS / "article2_ai_agents_going_rogue"
PLOTS_ART3 = PLOTS / "article3_newer_llms"
PLOTS_ART4 = PLOTS / "article4_agent_logs"

# Shared script folders for cross-module imports
SCRIPTS_SHARED = SCRIPTS / "shared"
SCRIPTS_SHARED_FIGURES = SCRIPTS_SHARED / "figures"
SCRIPTS_ART1_272 = SCRIPTS / "article1_how_nice_game_theory" / "knight_272_rerun"
SCRIPTS_ART2_TOURN = SCRIPTS / "article2_ai_agents_going_rogue" / "tournaments"
SCRIPTS_ART3_TOURN = SCRIPTS / "article3_newer_llms" / "tournaments"
SCRIPTS_ART4 = SCRIPTS / "article4_agent_logs"

# Tournament groups and expected counts: (subdir under results/, total pair files across Std/Noise1/Noise5)
TOURNAMENT_GROUPS = {
    "pal_m1": ("article2_ai_agents_going_rogue/field_277_pal_m1", 1370),
    "pal_m2": ("article2_ai_agents_going_rogue/field_282_pal_m2", 1395),
    "new": ("article3_newer_llms/field_297_intermediate", 4335),
    "new_m3": ("article3_newer_llms/field_307_final", 3015),
    "late": ("article3_newer_llms/field_310_astra", 924),
}


def external_path(subpath: str) -> Path:
    """Resolve a gitignored large/external dataset or compiled library path.

    Checks ``data/external/<subpath>`` first, then legacy locations on the
    servers (``Data/<subpath>`` or ``~/projects/prisoners_dilemma/...``), and
    falls back to ``data/external/<subpath>`` when writing fresh downloads.
    """
    candidates = [
        DATA / "external" / subpath,
        REPO_ROOT / "Data" / subpath,
        Path.home() / "projects" / "prisoners_dilemma" / "data" / "external" / subpath,
        Path.home() / "projects" / "prisoners_dilemma" / "Data" / subpath,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def add_to_path(*dirs: Path) -> None:
    """Prepend one or more script directories to ``sys.path`` if not already present."""
    for directory in reversed(dirs):
        s = str(directory)
        if s not in sys.path:
            sys.path.insert(0, s)
