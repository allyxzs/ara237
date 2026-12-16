.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara237 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara237 demo

grafico:
	./bin/ara237 grafico assets/grafico.svg

serve:
	./bin/ara237 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara237 grafico /tmp/grafico-237.svg
	diff assets/grafico.svg /tmp/grafico-237.svg
	./bin/ara237 demo > /dev/null
	./bin/ara237 avaliar exemplo/peticao-exemplo.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
