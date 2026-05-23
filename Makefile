check:
	bash scripts/check_dependencies.sh

install:
	bash scripts/install_dependencies.sh

run:
	bash scripts/run_suite.sh --duration 60 --repetitions 3 --scenarios "1 2 4 8 16 32" --cooldown 15 --cpu-method matrixprod --output results

dry-run:
	bash scripts/run_suite.sh --dry-run

validate:
	python3 scripts/validate_results.py --results results

plots:
	python3 scripts/plot_results.py --input results/latest/processed/summary.csv --output results/latest/figures

clean:
	find results -mindepth 1 ! -name '.gitkeep' -exec rm -rf {} +

