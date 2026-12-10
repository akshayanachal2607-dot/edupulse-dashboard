# AI_USAGE.md

**Name:** Akshaya | **Register No:** 25SBAI008 | **Challenge:** D (Assessment Insights Dashboard)

## Tools used
- **Claude (Anthropic)**: the only AI tool I used for this project.

## What I used it for
| Area | How AI helped |
|---|---|
| Planning | Choosing Challenge D, deciding the features, the at-risk rules and the project structure |
| Sample data | Generating 30 synthetic students in `students.csv`, including boundary cases such as attendance exactly 75 |
| Code | First drafts of `validation.py`, `analysis.py`, `app.py` and `tests/test_analysis.py` |
| Design | Dashboard layout and colours, based on a reference dashboard image that I picked |
| Debugging | Fixing setup problems (a file saved as `.txt`, commands run in the wrong folder, a missing `app.py`) |
| Documentation | Drafts of `README.md`, `AI_USAGE.md` and `requirements.txt` |
| Video | Compressing my screen recording to a smaller file size |

## What I did myself
- Chose the challenge and the final design (I picked the reference dashboard style)
- Created the project folder and every file on my own laptop, and installed the libraries
- Ran the app and the tests myself and fixed the setup problems that came up
- Moved the sliders, uploaded `bad_data.csv` and checked the results on screen
- Took all the screenshots and recorded the demo video with my own voice
- Read through the README and this file and corrected them

## How I checked the AI output
1. **Ran the tests:** `python -m pytest tests -v` gives 15 passed on my laptop.
2. **Checked the numbers by hand:** the dataset was designed so I know which students should be flagged (S005, S007, S010, S011, S015, S023, S024, S025). The dashboard shows exactly these 8.
3. **Checked boundary cases:** attendance exactly 75 is not flagged (S022), and a drop of only 9 marks is not flagged (S017).
4. **Tested bad input:** I uploaded `bad_data.csv` and confirmed the app shows 5 clear errors instead of crashing.
5. **Checked the maths:** recovery target for S011 (average 37.25): the 4 tests add up to 149, an average of 40 over 5 tests needs 200, so 51 marks are needed.
6. **Used the sliders:** with attendance at 70 the at-risk count changed from 8 to 6, because S005 (72%) and S015 (74%) are no longer below the limit. This matched what I expected.

## Things I found or changed
- My first `config.py` was saved as `config.py.txt`, so Python could not use it. I renamed it to `config.py`.
- I ran commands from the wrong folder at first, so Python could not find my files. I opened the terminal inside the project folder.
- The risk score and the at-risk flag can disagree: S019 has a higher score than S007 but is not flagged, because no rule is broken. I explained this in the README limitations.
- The slide suggested Python, SQL, Streamlit or React. I used Python, pandas and Streamlit and did not use SQL, because 30 records are easy to handle with pandas.
- I reduced the demo video size by compressing it, so the ZIP stays small.

## What I understand and can explain
- The 3 at-risk rules and where the thresholds are (`config.py`)
- How the risk score is calculated (weights 40/40/20) and how the level is decided
- How validation rejects bad rows and reports line numbers
- Why the tests cover boundary values
- How to change a threshold or a rule quickly (edit `config.py` or use the slider)


## Limits of AI help
AI wrote the first drafts. I did not accept the output blindly. I ran it, tested it and checked the results as described above.