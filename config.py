"""Central configuration. Every path, feature list and schedule lives here."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

BASE = Path(__file__).resolve().parent


@dataclass
class Config:
    base_dir: Path = BASE
    seed: int = 42
    schedule_hour: int = 2          # daily retraining time (24h clock)
    schedule_minute: int = 0
    test_mod: int = 5               # student_id % test_mod == 0  -> fixed test set
    cv_folds: int = 5
    db_url: str | None = None
    # ---- model features (base = Kaggle columns) ----
    num_features: list = field(default_factory=lambda: ["ssc_p", "hsc_p", "degree_p", "etest_p", "mba_p"])
    cat_features: list = field(default_factory=lambda: [
        "gender", "workex", "specialisation", "degree_t", "ssc_b", "hsc_b", "hsc_s"])
    # optional columns (used automatically when an upload provides them)
    optional_num: list = field(default_factory=lambda: ["cgpa", "internship_count", "backlogs", "projects"])
    optional_cat: list = field(default_factory=lambda: ["branch"])
    optional_min_coverage: float = 0.8   # optional column is used if >=80% of rows have it
    required_columns: list = field(default_factory=lambda: [
        "sl_no", "gender", "ssc_p", "hsc_p", "degree_p", "workex", "etest_p",
        "specialisation", "mba_p", "degree_t", "status", "salary"])
    pct_columns: list = field(default_factory=lambda: ["ssc_p", "hsc_p", "degree_p", "etest_p", "mba_p"])
    drift_numeric_sd: float = 0.5        # flag if mean shifts by > 0.5 SD
    drift_category_tvd: float = 0.25     # flag if category mix shifts by > 25 points
    drift_min_rows: int = 10
    lock_stale_seconds: int = 3600

    def __post_init__(self):
        self.base_dir = Path(self.base_dir)
        env_url = os.environ.get("PLACEMENT_DB_URL")
        if self.db_url is None and env_url:
            self.db_url = env_url
        sched = os.environ.get("PLACEMENT_SCHEDULE")  # e.g. "02:30"
        if sched:
            h, m = sched.split(":")
            self.schedule_hour, self.schedule_minute = int(h), int(m)

    # ---- derived paths ----
    @property
    def uploads_dir(self): return self.base_dir / "uploads"
    @property
    def processed_dir(self): return self.uploads_dir / "processed"
    @property
    def models_dir(self): return self.base_dir / "models"
    @property
    def logs_dir(self): return self.base_dir / "logs"
    @property
    def data_dir(self): return self.base_dir / "data"
    @property
    def schema_path(self): return BASE / "db" / "schema.sql"
    @property
    def analysis_sql_path(self): return BASE / "sql" / "analysis.sql"
    @property
    def lock_path(self): return self.base_dir / "pipeline.lock"
    @property
    def database_url(self):
        return self.db_url or f"sqlite:///{self.base_dir / 'placement.db'}"

    def ensure_dirs(self):
        for d in (self.uploads_dir, self.processed_dir, self.models_dir, self.logs_dir, self.data_dir):
            d.mkdir(parents=True, exist_ok=True)
