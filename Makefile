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
d60: d60-cad d60-sim d60-test
d60-cad:
	python3 d60/cad/build.py && python3 d60/cad/visual.py
d60-sim:
	python3 d60/sim/plots.py
d60-test:
	python3 -m pytest -q d60/tests
d60-renders:
	python3 tools/render_vtk.py d60
d60-page:
	python3 site/make_page.py d60/site/page.py
	python3 tools/build_standalone.py $(THREE) d60 d60/unskinny-d60.html docs/d60/index.html
d60-builder:
	python3 d60/builder/drawings.py && python3 d60/builder/wiring.py && python3 d60/builder/assembly.py
	cd d60/builder && python3 -c "import weasyprint; weasyprint.HTML('pack.html', base_url='.').write_pdf('Unskinny_D60_Builder_Package.pdf')"
clean:
	rm -rf out/*
d30: d30-cad d30-sim d30-test
d30-cad:
	python3 d30/cad/build.py && python3 d30/cad/visual.py
d30-sim:
	python3 d30/sim/plots.py && python3 d30/sim/fights.py
d30-pitch:
	python3 d30/pitch/make_deck.py && cp d30/pitch/Unskinny_D30_Team_Pitch.pdf docs/d30/
d30-test:
	python3 -m pytest -q d30/tests
d30-renders:
	python3 tools/render_vtk.py d30
d30-page:
	python3 site/make_page.py d30/site/page.py
	python3 tools/build_standalone.py $(THREE) d30 d30/unskinny-d30.html docs/d30/index.html
d30-builder:
	python3 d30/builder/drawings.py && python3 d30/builder/wiring.py && python3 d30/builder/assembly.py
	cd d30/builder && python3 -c "import weasyprint; weasyprint.HTML('pack.html', base_url='.').write_pdf('Unskinny_D30_Builder_Package.pdf')"
clean:
	rm -rf out/*
.PHONY: all cad visual sim test renders page builder clean h60 h60-cad h60-sim h60-test h60-renders h60-page h60-builder d60 d60-cad d60-sim d60-test d60-renders d60-page d60-builder d30 d30-cad d30-sim d30-test d30-renders d30-page d30-builder
