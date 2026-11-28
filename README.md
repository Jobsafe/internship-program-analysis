# Internship Program Analysis

Analyzing internship enrollment, completion, and dropouts to find what helps interns finish the program.

## Objective
Find the key success factors behind internship completion by looking at department, duration, and mentor interaction.

## What this project does
1. **Collects data** on enrollment, completion, and dropouts
2. **Finds trends** by department, internship duration, and mentor interaction
3. **Visualizes results** using Python (Matplotlib)

## Dashboard
![Dashboard](dashboard.png)

![Dropout timing](dropout_timing.png)

## Key findings
- Overall completion rate: **63%** (189 of 300 interns)
- **Mentor interaction matters most.** Completion goes from 38% (no sessions) to 83% (3-4 sessions per week)
- **Cloud Computing has the lowest completion rate (47%)**, Graphic Design the highest (80%)
- **Duration shows no clear pattern** in this data
- **65% of dropouts happen in the first 3 weeks**, so early support is important

## Recommendations
- Make sure every intern has at least 2 mentor sessions per week
- Give extra support to the Cloud Computing track
- Add strong onboarding and check-ins in weeks 1-3

## Files
| File | Description |
|---|---|
| `analysis.py` | Collects data, calculates trends, creates charts |
| `internship_data.csv` | Dataset used in the analysis |
| `dashboard.png` | Main dashboard with 4 charts |
| `dropout_timing.png` | When interns drop out |
| `requirements.txt` | Python libraries needed |

## How to run
```
pip install -r requirements.txt
python analysis.py
```


## Tools
Python, Pandas, NumPy, Matplotlib
