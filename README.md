# Checkers search

Compare Minimax and Alpha-Beta on the same positions. The evaluation combines material, kings, advancement and board placement. The game framework comes from the course.

The benchmark uses repeatable starting positions and a 500-move cap. A capped game is recorded as a draw. Repeated timings describe computational cost and do not establish playing strength. Run python play.py on a desktop to play as red.

## Run locally

Use Python 3.12 in a virtual environment. From the repository root run

```sh
python -m pip install -r requirements.txt
python run.py
```

Open [the experiment notebook](experiment.ipynb) in Jupyter with the same interpreter to inspect or rerun each step. Run cells in order from this directory.

University of Tehran · Artificial Intelligence coursework · Portfolio edition. Course templates and support materials are credited to the teaching team.

## Benchmark notes

Both algorithms gave the same root scores at depths 1–4 on the initial board (−0.6, 0, −0.2, 0 after rounding). At depth 3, the original five-run mean time per game fell from 1.333 s to 0.762 s with pruning. Both versions reached the 500-move cap. A cycle is possible. Timing depends on the machine, and the default demonstration runs one game per setting. The Pygame window is optional for the benchmark.
