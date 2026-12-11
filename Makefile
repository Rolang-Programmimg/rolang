CC      ?= cc
CFLAGS  ?= -std=c11 -O2 -Wall -Wextra -g
PREFIX  ?= $(HOME)/.local
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Linux)
LDLIBS  = -ldl
endif

all: rolang

rolang: src/rolang.c src/emit.c src/emit.h
	$(CC) $(CFLAGS) -pthread -o $@ $< -lm $(LDLIBS)

install: rolang
	install -d $(DESTDIR)$(PREFIX)/bin
	install -m 0755 rolang $(DESTDIR)$(PREFIX)/bin/rolang

test: rolang
	./tests/run_tests.sh ./rolang

clean:
	rm -f rolang

VERSION ?= $(shell awk '/ROLANG_VERSION/{gsub(/"/,"",$$3); print $$3; exit}' src/rolang.c)

# Source tarball for distribution (no build artifacts, no .git).
dist: rolang-$(VERSION).tar.gz

rolang-$(VERSION).tar.gz:
	mkdir -p rolang-$(VERSION)
	cp -r src examples study editor assets tests benchmarks Makefile README.md SPEC.md GUIDE.md LICENSE rolang-$(VERSION)/
	tar czf $@ rolang-$(VERSION)
	rm -rf rolang-$(VERSION)

.PHONY: all install test clean dist
