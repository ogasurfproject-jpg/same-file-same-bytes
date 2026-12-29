all:
	python3 run.py

clean:
	python3 -c "import shutil; shutil.rmtree('output', ignore_errors=True)"

.PHONY: all clean
