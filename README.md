# EduPulse: Early Warning Dashboard

**Challenge D: Assessment Insights Dashboard**
Name: Akshaya | Register No: 25SBAI008 | PSGR Krishnammal College for Women

## What it does
EduPulse reads student scores and attendance, flags at-risk students, and explains why each one was flagged. It also shows how many marks a struggling student needs in the next test to recover.

## Features
- Loads `students.csv` (30 synthetic students) or any uploaded CSV
- Input validation with line-by-line error messages (bad data never crashes the app)
- Risk flag using 3 rules, a risk score (0-100) and a level (Low, Medium, High)
- Reason tags for every flagged student
- Recovery target for students with a low average
- What-if sliders: change thresholds and see results update live
- Charts: average score trend, attendance vs average, risk levels, student vs class
- Export of the flagged list as CSV

## Setup and run

Requires Python 3.9 or newer.

```
pip install -r requirements.txt
python -m streamlit run app.py
```

Then open http://localhost:8501.

## Run the tests

```
python -m pytest tests -v
```

15 tests, all passing (see `screenshots/tests_passed.png`).

## At-risk rules
A student is flagged if any one rule is true:
1. Attendance is below 75%
2. Average of 4 tests is below 40
3. Scores fall in the last 3 tests (test2 > test3 > test4) and the total drop is more than 15 marks

All thresholds live in `config.py` and can be changed with the dashboard sliders.

## Risk score and level
- Risk score (0-100) is a weighted mix: attendance 40%, average 40%, trend 20% (set in `config.py`).
- Level is High if 2 or more rules are hit or the score is 40 or above, Medium if 1 rule is hit, otherwise Low.
- The flag decides "at risk or not". The score is only used for ranking.

## Project structure
```
app.py             Streamlit dashboard
analysis.py        metrics, flags, risk score, reasons, recovery target
validation.py      CSV loading and data checks
config.py          thresholds and weights
requirements.txt   Python libraries
students.csv       sample data (30 synthetic students)
bad_data.csv       sample invalid file for the validation demo
tests/             pytest tests
screenshots/       app and test screenshots
demo_video.mp4     demo video
AI_USAGE.md        AI tools used and how output was checked
```

## Sample data
`students.csv` has 30 made-up students with attendance and 4 test scores. It includes boundary cases (for example, attendance exactly 75). No real student information is used.

## Assumptions and limitations
- A student can have a high risk score but not be flagged if no rule is broken (for example, an average of 41 is close to the limit but above it).
- The decline rule only looks at tests 2 to 4. A drop from test 1 to test 2 only is not detected.
- Recovery target is calculated only for students flagged for a low average.
- Everything runs locally on one machine.

## What is incomplete
- No login or user accounts
- No database, data comes only from a CSV file
- Supports exactly 4 tests (test1 to test4)
- Recovery target for low attendance (how many classes to attend) is not calculated