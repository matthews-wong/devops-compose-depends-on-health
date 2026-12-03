.PHONY: test lint-fixtures validate

test:
	python3 -m unittest discover -s tests -t .

# good.yaml must be clean; bad.yaml must fail, otherwise the linter is a no-op
lint-fixtures:
	python3 depends_on_health.py fixtures/good.yaml
	! python3 depends_on_health.py fixtures/bad.yaml >/dev/null

validate: test lint-fixtures
