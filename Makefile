.PHONY: build test serve clean

PORT ?= 8080

build:
	python3 scripts/build.py --out dist

test:
	python3 -m unittest discover -s scripts -v

serve: build
	python3 -m http.server "$(PORT)" --bind 127.0.0.1 --directory dist

clean:
	rm -rf dist
