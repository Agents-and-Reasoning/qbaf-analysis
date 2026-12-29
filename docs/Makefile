SPHINXOPTS  ?= -W --keep-going
SPHINXBUILD ?= python3 -m sphinx

.PHONY: html clean

html:
	$(SPHINXBUILD) -b html $(SPHINXOPTS) source build/html

clean:
	rm -rf build
