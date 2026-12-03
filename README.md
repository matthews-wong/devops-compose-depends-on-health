# devops-compose-depends-on-health

A small linter for Docker Compose files. It checks that `depends_on` actually
waits for something meaningful.

Compose starts a dependent container as soon as the dependency has *started*,
not when it is *ready*. The fix is `condition: service_healthy`, but that only
works if the dependency defines a healthcheck. This tool finds the cases where
the wiring is missing or broken.

## Rules

| Id | Meaning |
| --- | --- |
| `DOH001` | `condition: service_healthy` points at a service with no healthcheck (Compose refuses to start it) |
| `DOH002` | `depends_on` points at a service that does not exist |
| `DOH003` | short-form `depends_on` on a service that defines a healthcheck, so readiness is ignored |
| `DOH004` | the dependency's healthcheck is disabled (`disable: true` or `test: ["NONE"]`) |

## Usage

```sh
python3 -m pip install -r requirements.txt
python3 depends_on_health.py compose.yaml
```

Exit code is `1` when any finding is reported, `0` otherwise.

## Example

`fixtures/bad.yaml` triggers every rule:

```
fixtures/bad.yaml: DOH001 [api] 'cache' has no healthcheck but is awaited with service_healthy
fixtures/bad.yaml: DOH003 [api] 'db' defines a healthcheck but depends_on does not wait for it
fixtures/bad.yaml: DOH004 [api] healthcheck of 'legacy' is disabled
fixtures/bad.yaml: DOH002 [api] depends_on 'queue' is not defined in services
```

## Limits

Only a single file is read: `extends`, `include` and profiles are not
resolved, and `${VAR}` interpolation is left as-is.

## Validate

```sh
make validate
```
