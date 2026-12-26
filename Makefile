CXXFLAGS ?= -O2 -Wall -Wextra -std=c++17
ISO ?= F1_PRO.iso
.PHONY: all run check
all: gallery f1man core.so
gallery: gallery.cpp disc.hpp
	$(CXX) $(CXXFLAGS) gallery.cpp -o gallery
f1man: main.cpp disc.hpp finance.hpp
	$(CXX) $(CXXFLAGS) main.cpp -o f1man
run: all
	python career.py "$(ISO)"
.PHONY: viewer
viewer: gallery core.so
	python hd.py "$(ISO)"
check: all check-native
	python test_officina.py "$(ISO)"
	python test_sinistri.py "$(ISO)"
	python test_sessione.py "$(ISO)"
	python test_monitor.py "$(ISO)"
	python test_serbatoio.py "$(ISO)"
	python test_agenda.py "$(ISO)"
	python test_garage361.py "$(ISO)"
	python test_treni.py "$(ISO)"
	python test_partenza.py "$(ISO)"
	python test_weekend.py "$(ISO)"
	python test_prove.py "$(ISO)"
	python test_collaudo345.py "$(ISO)"
	python test_cantieri347.py "$(ISO)"
	python test_gestione348.py "$(ISO)"
	python test_disegno349.py "$(ISO)"
	python test_versioni350.py "$(ISO)"
	python test_profili351.py "$(ISO)"
	python test_stagioni352.py "$(ISO)"
	python test_investimenti353.py "$(ISO)"
	python test_banca354.py "$(ISO)"
	python test_merchandising355.py "$(ISO)"
	python test_spese356.py "$(ISO)"
	python test_materiali357.py "$(ISO)"
	python test_promesse358.py "$(ISO)"
	python test_costi359.py "$(ISO)"
	python test_galleria346.py "$(ISO)"
	python test_tecnica.py "$(ISO)"
	python test_montaggio.py "$(ISO)"
	python test_impegni.py "$(ISO)"
	python test_ponte.py "$(ISO)"
	python test_input.py
	python test_clock.py "$(ISO)"
	python test_storage.py "$(ISO)"
	python test_cash.py "$(ISO)"
	python test_balance.py "$(ISO)"
	python test_pilot.py "$(ISO)"
	bash test.sh "$(ISO)"
	python test_hd.py "$(ISO)"
	python test_notes.py "$(ISO)"
	python test_offices.py "$(ISO)"
	python test_career.py "$(ISO)"
	python test_economy.py "$(ISO)"
	python test_classic.py "$(ISO)"
	python test_finance.py "$(ISO)"
	python test_annata.py "$(ISO)"
	python test_rivali.py "$(ISO)"
	python test_risultati.py "$(ISO)"
	python test_reparti.py "$(ISO)"
	python test_meccanici.py "$(ISO)"
	python test_mercato_tecnici.py "$(ISO)"
	python test_staff339.py "$(ISO)"
	python test_ricambio.py "$(ISO)"
	python test_forniture.py "$(ISO)"
	python test_desk.py "$(ISO)"
	python test_front.py "$(ISO)"
	python test_cards.py "$(ISO)"
	python test_workshop.py "$(ISO)"
	python test_production.py "$(ISO)"
	python test_mechanics.py "$(ISO)"
	python test_bank.py "$(ISO)"
	python test_detail.py "$(ISO)"
	python test_effects.py "$(ISO)"
	python test_layout.py "$(ISO)"
	python test_polish.py "$(ISO)"
	python test_season.py "$(ISO)"
	python test_mail.py "$(ISO)"
	python test_contracts.py "$(ISO)"
	python test_market.py "$(ISO)"
	python test_piloti344.py "$(ISO)"
	python test_engineers.py "$(ISO)"
.PHONY: notes
notes: all
	python notes.py "$(ISO)"

.DEFAULT_GOAL := release
.PHONY: release
release: all import-assets launcher.cpp storage.cpp costs.cpp personnel.cpp motore/ponte.cpp input.cpp core.cpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) $$(python3-config --includes) -DPYROOT=\"$$(python3-config --prefix)\" launcher.cpp storage.cpp costs.cpp personnel.cpp motore/ponte.cpp input.cpp core.cpp -rdynamic $(VIDEO) $(JSONLIB) -o build/launcher $$(python3-config --embed --ldflags) -Wl,-rpath,$$(python3-config --prefix)/lib
	@set -eu; mkdir -p dist; tmp=$$(mktemp -d dist/.pack.XXXXXX); \
	trap 'rm -rf "$$tmp"' EXIT; \
	cp build/launcher "$$tmp/F1man"; \
	cp -r VERSION ambienti "$$tmp/"; \
	mv build/data "$$tmp/"; \
	python3 -c 'import py_compile,sys; [py_compile.compile(m+".py",sys.argv[1]+"/"+m+".pyc",m+".py",doraise=True) for m in sys.argv[2:]]' "$$tmp" $(MODULES); \
	(cd "$$tmp" && zip -q -r payload.zip data ambienti VERSION *.pyc && cat payload.zip >>F1man && mv F1man game.zip && zip -q -A game.zip && mv game.zip F1man && chmod +x F1man); \
	"$$tmp/F1man" --test; mv "$$tmp/F1man" dist/F1man

MODULES := $(shell cat game-modules.txt)
.PHONY: import-assets check-native
import-assets: gallery f1man
	@test -f "$(ISO)" || { echo "Indica la ISO con make ISO=/percorso/F1_PRO.iso"; exit 1; }
	mkdir -p build/data
	./f1man "$(ISO)" >build/data/index 2>build/import.log
	@set -e; for key in roster offices economy finance technical laps cargo climate calendar; do \
	./f1man "$(ISO)" --$$key >build/data/$$key 2>>build/import.log; done
	./gallery "$(ISO)" --pack >build/data/risorse03.bin 2>build/gallery.log
	@for key in index roster offices economy finance technical laps cargo climate calendar risorse03.bin; do test -s build/data/$$key || exit 1; done

check-native: build/test_salario build/test_reparti build/test_garage build/test_stagione build/test_stato322
	./build/test_salario
	./build/test_reparti
	./build/test_garage
	./build/test_stagione
	./build/test_stato322

build/test_garage: test_garage.cpp motore/garage.hpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) -UNDEBUG test_garage.cpp -o $@

JSONLIB := $(if $(wildcard /usr/include/json-c/json.h),-ljson-c,-l:libjson-c.so.5)
VIDEO := $(shell if test -f /usr/include/SDL3/SDL.h; then echo -lSDL3; else echo -DUSE_SDL2 -l:libSDL2-2.0.so.0; fi)
core.so: storage.cpp costs.cpp personnel.cpp motore/ponte.cpp input.cpp core.cpp Makefile $(wildcard motore/*.hpp)
	$(CXX) $(CXXFLAGS) -shared -fPIC storage.cpp costs.cpp personnel.cpp motore/ponte.cpp input.cpp core.cpp $(VIDEO) $(JSONLIB) -o $@

build/test_stagione: test_stagione.cpp motore/calendario1997.hpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) -UNDEBUG test_stagione.cpp -o $@

build/test_stato322: test_stato322.cpp storage.cpp motore/stato322.hpp motore/calendario1997.hpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) -UNDEBUG test_stato322.cpp storage.cpp $(JSONLIB) -o $@

build/test_reparti: test_reparti.cpp $(wildcard motore/*.hpp)
	mkdir -p build
	$(CXX) $(CXXFLAGS) -UNDEBUG test_reparti.cpp -o $@

build/test_salario: test_salario.cpp personnel.cpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) -UNDEBUG $^ -o $@

# Importatori compilati per il sistema ospite, motore e launcher per Windows x64.
.PHONY: windows
windows: import-assets
	bash build-windows.sh $(MODULES)
