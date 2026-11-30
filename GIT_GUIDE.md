# Team Git guide (4 people, no conflicts)

## The golden rule
**Each person only edits their own file(s).** Because nobody edits the same file, Git always merges automatically.

| File | Owner |
|---|---|
| `task1_functions/` (download, load, clean, indicators) and `Main.ipynb` | Titouan |
| `task2_functions/function1.py` (aggregation + Apriori) | Paul |
| `task2_functions/function2.py` (Prophet forecast) | Titouan |
| `task2_functions/function3.py` (spatial clustering + second dataset) | Fabiola |
| `task3_functions/` (dashboard), `main_function.py`, `README.md`, `requirements.txt`, `Rogissart_notebook.ipynb` | Clément |

## The contract of task 2
Your file already exists with **empty functions** (bodies marked `TODO (your name)`). `main()` already calls them, so:
- **keep the function names, the inputs and the outputs** written in the `# Function / # Input / # Output` comments;
- replace the body, then delete the `if ... is None: return make_placeholder_figure(...)` lines;
- plot functions **return** a plotly figure (no `fig.show()`): Clément puts the same figure in the dashboard;
- need another parameter? Give it a default value (`def f(df, top_n=10)`), so `main()` keeps working;
- need a new library? Tell Clément so he adds it to `requirements.txt`.

Test your part from a notebook opened in the repo folder:
```python
from main_function import main
app = main(run_server=False)        # runs everything, writes Rogissart_dashboard.html, no server
```

## Every work session
```bash
git pull                             # 1. get the work of the others
# ... work on YOUR file only ...
git add task2_functions/function1.py # 2. add only your file(s), never "git add ." (it would add __pycache__ or test files)
git commit -m "Paul: aggregation query"
git pull --rebase                    # 3. get what was pushed meanwhile
git push                             # 4. send
```

## If something goes wrong
- `git status` tells you what is modified and what to do.
- Push refused (*rejected, fetch first*): run `git pull --rebase` then `git push` again.
- You modified someone else's file by mistake: `git checkout -- path/to/file` (this cancels your changes in that file).
