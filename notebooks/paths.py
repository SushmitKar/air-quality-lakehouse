from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Raw Dirs
EPA_RAW = ROOT / "data" / "raw" / "epa"
NOAA_RAW = ROOT / "data" / "raw" / "noaa"

# Output Dirs
BRONZE_DIR = ROOT / "data" / "bronze"

# Bronze Dirs
(BRONZE_DIR / "epa").mkdir(parents=True, exist_ok=True)
(BRONZE_DIR / "noaa").mkdir(parents=True, exist_ok=True)