# AGENTS.md

`HiveMind-matrix-bridge` is a HiveMind satellite whose input and output are a Matrix room. It sends a message to `hivemind-core` as `recognizer_loop:utterance` and posts the spoken answer in the room.

## Map

| Path | Content |
| :--- | :--- |
| `hm_matrix_bridge/__init__.py` | `HiveMindMatrixBridge`: trigger, question to the server, send retry |
| `hm_matrix_bridge/__main__.py` | `HiveMind-matrix run` command |
| `hm_matrix_bridge/matrixapi.py` | `MatrixBot`: `matrix_client` login, room listener, send pacing |
| `tests/` | Unit tests; `tests/e2e/` runs a real `hivemind-core` in the test process |
| `Dockerfile` | Container image |
| `docs/index.md` | Reading order of the user docs |

## Setup and test

```bash
uv venv && uv pip install --python .venv/bin/python --prerelease=allow -e ".[test,e2e]"
.venv/bin/python -m pytest tests/ -q
```

Two tests in `tests/e2e/` fail with `refusing to pin a server key` (issue 62).

## Rules

- The server connection is `HiveMindSolver` from `ovos-solver-hivemind-plugin`, built with `autoconnect`. It reads the shared identity file.
- `get_spoken_answer` blocks. It runs on the listener thread of `matrix_client`.
- All sends go through `MatrixBot.send_text`, which keeps the interval between sends.
- The server controls which message types the client can send. The bridge sends only `recognizer_loop:utterance`.
- Post the server answer without changes. The fixed text `Error` is the only text that the bridge writes.

## Pull requests

- Open a draft pull request against `dev`. Do not push to `dev` or `master`.
- Use conventional commits. Use `feat:` only for a change that a user can see.
- Keep floor pins only, with no lockfile. Do not add a GPL or AGPL dependency.
- Put an AI disclosure at the top of each pull request and issue that an agent writes.
- Do not edit `CHANGELOG.md` or `version.py`.
