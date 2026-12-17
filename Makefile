THREE ?= ../three/package
all: cad sim test
cad:
	python3 cad/build.py
visual:
	python3 cad/visual.py
sim:
	python3 sim/plots.py
test:
	python3 -m pytest -q tests
renders:
	python3 tools/render_vtk.py
page:
	python3 site/make_page.py site/mk3_page.py
	python3 tools/build_standalone.py $(THREE)
builder:
	python3 builder/drawings.py && python3 builder/wiring.py && python3 builder/assembly.py
	cd builder && python3 -c "import weasyprint; weasyprint.HTML('pack.html', base_url='.').write_pdf('Unskinny_MkIII_Builder_Package.pdf')"
clean:
	rm -rf out/*
.PHONY: all cad visual sim test renders page builder clean
