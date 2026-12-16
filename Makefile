.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara273 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara273 demo

grafico:
	./bin/ara273 grafico assets/grafico.svg

serve:
	./bin/ara273 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara273 grafico /tmp/grafico-273.svg
	diff assets/grafico.svg /tmp/grafico-273.svg
	./bin/ara273 demo > /dev/null
	./bin/ara273 conectar exemplo/pessoas.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
