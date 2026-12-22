PY ?= .venv/bin/python
JUPYTER ?= .venv/bin/jupyter
JUPYTER_KERNEL ?= retail-analytics
RENDER_R = Rscript --vanilla -e 'rmarkdown::render("superstore_eda.Rmd", quiet = TRUE)'

.PHONY: setup audit notebooks exercises all test lint

setup:      ## create the virtual environment, install the package with notebook and test tools, register its Jupyter kernel
	python3 -m venv .venv && $(PY) -m pip install -e ".[dev,notebooks]"
	$(PY) -m ipykernel install --sys-prefix --name retail-analytics --display-name "retail-analytics (venv)"

audit:      ## re-run the dashboards' formulas as submitted and measure each problem (reports/results/audit.json)
	$(PY) scripts/audit.py > /dev/null

notebooks:  ## execute the two analysis notebooks in place (figures go to reports/figures)
	$(JUPYTER) nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=$(JUPYTER_KERNEL) notebooks/*.ipynb

exercises:  ## re-run the tidy-data notebook, the SQL schema checks and the R Markdown EDA (needs R)
	$(JUPYTER) nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=$(JUPYTER_KERNEL) exercises/tidy_data/tidy_data.ipynb
	$(PY) exercises/sql_schema/check_schema.py
	cd exercises/r_eda && $(RENDER_R)

all: audit notebooks exercises

test:
	$(PY) -m pytest -q

lint:
	$(PY) -m ruff check src scripts tests exercises && $(PY) -m ruff format --check src scripts tests exercises
