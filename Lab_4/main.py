from pathlib import Path

from experiments import run_base_experiments, run_sensitivity
from visualization import save_plots, save_tables


def main() -> None:
    base = run_base_experiments()
    sensitivity = run_sensitivity(base[0].parameters)
    results_dir = Path(__file__).resolve().parent / "results"

    save_tables(base, sensitivity, results_dir / "tables")
    save_plots(base, sensitivity, results_dir / "plots")

    print(f"Zakończono {len(base)} eksperymentów podstawowych i {len(sensitivity)} wariantów analizy wrażliwości.")
    print(f"Zapisano tabele CSV i wykresy PNG w katalogu {results_dir}.")


if __name__ == "__main__":
    main()
