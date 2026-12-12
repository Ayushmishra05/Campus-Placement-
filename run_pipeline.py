"""CLI for the self-learning pipeline.

  python run_pipeline.py --init data/Placement_Data_Full_Class.csv   # load base data + train first model
  python run_pipeline.py --once                                      # run now (skips if uploads/ is empty)
  python run_pipeline.py --once --force                              # retrain now even without new files
  python run_pipeline.py --daemon                                    # run every day at the configured time
  python run_pipeline.py --rollback 3                                # make model version 3 active again
"""
import argparse
import shutil
from pathlib import Path

from config import Config
from pipeline.scheduler import Scheduler, setup_logging


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--init", metavar="CSV", help="copy this CSV into uploads/ and run the pipeline")
    ap.add_argument("--once", action="store_true", help="run the pipeline once")
    ap.add_argument("--force", action="store_true", help="retrain even if there is no new file")
    ap.add_argument("--daemon", action="store_true", help="run daily at the configured time")
    ap.add_argument("--rollback", type=int, metavar="VERSION", help="activate an earlier model version")
    a = ap.parse_args()
    cfg = Config(); cfg.ensure_dirs(); setup_logging(cfg)
    sch = Scheduler(cfg)
    if a.rollback is not None:
        sch.rollback(a.rollback); print(f"Model version {a.rollback} is now active."); return
    if a.init:
        shutil.copy(Path(a.init), cfg.uploads_dir / Path(a.init).name)
        res = sch.run_pipeline(force=True); print(res["message"]); return
    if a.once:
        res = sch.run_pipeline(force=a.force); print(res["message"]); return
    if a.daemon:
        print(f"Scheduler running; pipeline fires daily at {cfg.schedule_hour:02d}:{cfg.schedule_minute:02d}. Ctrl+C to stop.")
        try:
            sch.schedule().start()
        except (KeyboardInterrupt, SystemExit):
            pass
        return
    ap.print_help()


if __name__ == "__main__":
    main()
