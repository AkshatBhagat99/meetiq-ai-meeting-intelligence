PYTHON ?= python

setup:
	$(PYTHON) -m pip install -r requirements.txt

pipeline:
	PYTHONPATH=src $(PYTHON) scripts/run_pipeline.py

app:
	PYTHONPATH=src streamlit run app/streamlit_app.py

test:
	PYTHONPATH=src pytest

clean:
	rm -f data/meetiq.db models/*.joblib models/*.json
