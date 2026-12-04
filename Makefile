.PHONY: run test benchmark docker-run

run:
	pytest -v && python -m src.benchmark

test:
	pytest -v

benchmark:
	python -m src.benchmark

docker-run:
	docker build -t yubi-voice-auditor . && docker run --rm yubi-voice-auditor
