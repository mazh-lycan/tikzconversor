.PHONY: install example check clean

install:
	./install.sh

example:
	.venv/bin/tikz2jpeg examples/governance.tikz -o governance.jpg

check:
	.venv/bin/python -m unittest discover -s tests -q

clean:
	rm -f governance.jpg *.aux *.log *.pdf
