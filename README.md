# Campus Placement Data Analytics

Analyse which factors relate to campus placement and salary (SQL + charts), predict placement, **retrain the model automatically every day on newly uploaded data**, and search the records. DBMS + ML project.

Built on the Kaggle *Campus Recruitment* dataset (215 students, in `data/`). Real results from this code are in **RESULTS.md**; the EDA notebook is `notebooks/eda.ipynb`.

## Quick start (Python 3.10+)
```bash
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python run_pipeline.py --init data/Placement_Data_Full_Class.csv   # loads the data, trains model v1
python create_admin.py --username admin --role admin               # prompts for a password
python create_admin.py --username viewer --role viewer
streamlit run app/app.py
```
Sign in as admin to see the **Admin** tab; viewers get a read-only app.

## Daily self-learning
Each day, drop (or upload in the Admin tab) a CSV into `uploads/`, then either let the scheduler run it or run it yourself:
```bash
python run_pipeline.py --daemon          # keeps running; fires every day at 02:00 (change in config.py or PLACEMENT_SCHEDULE=23:30)
python run_pipeline.py --once            # run now (does nothing if uploads/ is empty)
python run_pipeline.py --once --force    # retrain now even without a new file
python run_pipeline.py --rollback 1      # make model version 1 active again
```
Cron alternative (instead of `--daemon`): `0 2 * * * cd /path/to/placement_analytics && .venv/bin/python run_pipeline.py --once`

What a run does: skip if no new file -> validate rows (bad rows go to `logs/rejected_*.csv`) -> append good rows -> train a challenger on all data -> compare with the current champion on the **same fixed test rows** -> promote only if accuracy **and** F1 are equal or better -> save a versioned model, write the registry and run log -> check for data drift. A lock file stops two runs overlapping, and one bad file never crashes the run.

## Upload format
Required columns: `sl_no, gender, ssc_p, hsc_p, degree_p, workex, etest_p, specialisation, mba_p, degree_t, status, salary` (see `data/Placement_Data_Full_Class.csv`). Percentages 0-100, `status` = Placed / Not Placed, placed students need a salary, unplaced salary stays blank. `sl_no` is the student id: **new students need new ids**; existing ids are rejected as duplicates (nothing is overwritten).
Optional: `ssc_b, hsc_b, hsc_s, cgpa, branch, internship_count, backlogs, projects, skills` (comma separated), `company`. Optional columns are used by the model automatically once at least 80% of rows have them.

## Layout
```
config.py            paths, features, schedule, seed (42)
db/                  schema.sql (tables, constraints, indexes, views) + Database class
ingestion/           DataIngestor: validate + append-only load + upload_log
ml/                  ModelTrainer, ModelRegistry (versions, promote, rollback), Predictor
services/            Analytics (SQL + importance), SearchService
pipeline/            Scheduler: the daily pipeline, drift check, lock
auth/                bcrypt login, admin / viewer roles
app/app.py           Streamlit: Dashboard, Model, Predict, Search, Admin
sql/analysis.sql     the analysis queries (JOIN, GROUP BY/HAVING, CTE, window functions)
notebooks/eda.ipynb  cleaning, EDA, SQL results, charts, written findings
tests/               23 pytest tests        make_results.py  regenerates RESULTS.md
```
Run the tests with `pytest -q` (about 1 to 2 minutes).

## Assumptions and honest limitations
* **Dataset:** the Kaggle data describes **MBA** students and has no CGPA / internship / skills / branch columns. Proxies used: CGPA -> `degree_p`, internships -> `workex`, skills -> `etest_p`, branch -> `specialisation`/`degree_t`. For B.Tech data, upload the optional columns above.
* **Small data:** 215 rows. The test set is 43 students, so test accuracy moves by several points between retrains; judge the model by the cross-validated score. The champion-challenger rule exists for this reason.
* **"Self-learning" = automated daily retraining** on all accumulated data, not online learning.
* **Salary model is weak** (cross-validated R2 is negative in RESULTS.md): the scores do not predict salary well. It is shown with its error and caveat, and placement is the main model.
* **Explanations:** per-prediction factors use an occlusion method (swap one input for the typical value and see how the probability changes), not SHAP. Feature importance is permutation importance.
* **Search:** SQL `LIKE` across several fields (parameterised, sort column whitelisted). SQLite FTS5 was not added. A simple phrase parser understands things like "placed above 3 lakh".
* **Database:** SQLite by default. Queries go through SQLAlchemy, but `schema.sql` uses SQLite syntax (`AUTOINCREMENT`, `executescript`); for PostgreSQL change those to `SERIAL`/`GENERATED` and set `PLACEMENT_DB_URL`.
* **Security:** passwords are bcrypt-hashed, SQL is parameterised, admin actions check the role. No names are stored. For real deployment put the app behind HTTPS.
* Associations in this data are not proof of cause.
