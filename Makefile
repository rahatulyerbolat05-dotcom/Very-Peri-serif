# Aspap Serif: build from the sources in data/ and tools/.
#   make            both styles, then fonts/ttf otf webfonts, docs/qa and the download in dist/
#   make regular    the Regular only (build/release, test copy in dist/test)
#   make quality    independent acceptance, FontBakery Universal and Hyperglot on build/release
#   make clean      remove build/
# Requires Python 3.12, requirements.txt + requirements-quality.txt, and git.

PY  := python3 -I
BROWSER ?= 0
REF := reference/instrument-serif/fonts/ttf/InstrumentSerif-Regular.ttf

.PHONY: all release family italic regular reference quality sources contour-audit clean

all: release

$(REF):
	bash tools/fetch_reference.sh

reference: $(REF)

regular: $(REF)
	$(PY) tools/build_regular_release.py
	$(PY) tools/make_test_copy.py

italic: regular
	$(PY) tools/italic_caps.py
	$(PY) tools/italic_lower.py
	$(PY) tools/italic_features.py

family: $(REF)
	$(PY) tools/refined_release.py
	$(PY) tools/variable_release.py

# The release is reproduced from pinned masters over the previous archive; the family name, version,
# baseline and SHA256 are in data/release-1.130/manifest.json. latest_pinned in data/params.json keeps the download link.
release: family
	$(PY) tools/check_name.py
	$(PY) tools/check_refined.py
	$(PY) tools/check_curves.py
	$(PY) tools/check_variable.py
	$(PY) tools/check_files.py
	$(PY) tools/check_family.py
	$(PY) tools/quality_family.py
	$(PY) tools/family_proof.py
	$(PY) tools/refined_proof.py
	$(PY) tools/optical_review.py
	$(PY) tools/package_release.py $(if $(filter 1,$(BROWSER)),--browser,)
	$(PY) tools/package_renamed_copy.py
	$(PY) tools/readme_header.py

quality:
	$(PY) tools/check_name.py
	$(PY) tools/check_refined.py
	$(PY) tools/check_curves.py
	$(PY) tools/check_variable.py
	$(PY) tools/check_files.py
	$(PY) tools/check_family.py
	$(PY) tools/quality_family.py

sources:
	$(PY) tools/build_sources.py
	$(PY) tools/check_sources.py

# Published files only: no outline changes, font rebuild or release packaging.
# A successful scan means complete parsing, not that the candidates are accepted.
contour-audit:
	$(PY) tools/check_contour_geometry.py
	$(PY) tools/contour_audit.py
	$(PY) tools/contour_audit_proof.py
	$(if $(filter 1,$(BROWSER)),node tools/check_contour_audit_browser.cjs,@:)

clean:
	rm -rf build
