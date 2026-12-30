# Probe, Predict, Plan: Hardware-Aware Test-Time Scaling on Personal Devices

Code, raw logs and paper source for the paper of the same name (Sneha Deshmukh, Datta Meghe College of Engineering).

**In one sentence:** a two-minute probe of a Mac predicts how fast reasoning models will run on it, so you can choose the most accurate setup (model size, thinking length, number of samples) that fits a time limit — tested under pre-registered rules on laptops it had never seen.

## Reproduce every number (about 3 minutes, any laptop CPU)

    pip install numpy matplotlib math-verify==0.9.0
    python reproduce_all.py
    python make_paper_figures.py   # paper figures (run after reproduce_all.py)

Output: `outputs/RESULTS_ALL.md` with every table in the paper. See `README_REPRODUCE.md` for details.

## What is in here

| Folder | Contents |
|---|---|
| `kit/mac_speed_test/` | The 2-minute probe + speed test that volunteers ran on their Macs |
| `kit/e2e_test/` | The end-to-end planner test (held-out problems) |
| `generation/` | Scripts that generated the accuracy runs (MLX on Apple Silicon) |
| `results_v2/`, `results_v3/`, `results_v4/` | Raw accuracy and timing logs from the reference M5 Pro |
| `devices/`, `e2e/` | Probe results, speed tests and end-to-end runs from five Macs |
| `prereg/` | Pre-registration files, unchanged since they were locked (dates inside); results write-ups scored afterwards |
| `paper/` | LaTeX source and figures |

The first names in the locked pre-registration files are labels for tracking each run.

GPQA-Diamond questions are **not** included, at the dataset authors' request; the logs keep only question IDs and predicted letters. To rerun GPQA, download the dataset from its official source.

## Run the probe on your own Mac

    cd kit/mac_speed_test && bash run_kit.sh

Requires Apple Silicon and `pip install mlx mlx-lm`.

## Citation

    @article{deshmukh2026probe,
      title   = {Probe, Predict, Plan: Hardware-Aware Test-Time Scaling on Personal Devices},
      author  = {Deshmukh, Sneha},
      year    = {2026},
      journal = {arXiv preprint arXiv:2612.40754}
    }

## License

Code: MIT (see `LICENSE`). MATH-500 problems in `benchmarks/` come from openai/prm800k under its own license.
