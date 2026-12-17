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
# Unskinny H60 heavyweight
h60: h60-cad h60-sim h60-test
h60-cad:
	python3 h60/cad/build.py && python3 h60/cad/visual.py
h60-sim:
	python3 h60/sim/plots.py
h60-test:
	python3 -m pytest -q h60/tests
h60-renders:
	python3 tools/render_vtk.py h60
h60-page:
	python3 site/make_page.py h60/site/page.py
	python3 tools/build_standalone.py $(THREE) h60 h60/unskinny-h60.html docs/h60/index.html
h60-builder:
	python3 h60/builder/drawings.py && python3 h60/builder/wiring.py && python3 h60/builder/assembly.py
	cd h60/builder && python3 -c "import weasyprint; weasyprint.HTML('pack.html', base_url='.').write_pdf('Unskinny_H60_Builder_Package.pdf')"
clean:
	rm -rf out/*
.PHONY: all cad visual sim test renders page builder clean h60 h60-cad h60-sim h60-test h60-renders h60-page h60-builder
