# AGENTS.md

`HiveMind-matrix-bridge` is a HiveMind satellite whose input and output are a Matrix room. It sends a message to `hivemind-core` as `recognizer_loop:utterance` and posts the spoken answer in the room.

## Map

| Path | Content |
| :--- | :--- |
| `hm_matrix_bridge/__init__.py` | `HiveMindMatrixBridge`: server connection, trigger, question, send retry |
| `hm_matrix_bridge/__main__.py` | `HiveMind-matrix run` command |
| `hm_matrix_bridge/matrixapi.py` | `MatrixBot`: `matrix_client` login, room listener, send pacing |
| `tests/` | Unit tests and a stand-in for a Matrix homeserver |
| `tests/e2e/` | Tests with a real `hivemind-core` in the test process |
| `Dockerfile` | Container image |
| `docs/index.md` | Reading order of the user docs |

## Setup and test

```bash
uv venv && uv pip install --python .venv/bin/python --prerelease=allow -e ".[test,e2e]"
.venv/bin/python -m pytest tests/ -q
```

## Rules

- The bridge builds its `HiveMessageBusClient`, connects it once, and gives it to `HiveMindSolver` with `bind()`. Do not use the `autoconnect` option of `HiveMindSolver`: it connects without a retry limit.
- `connect()` gets `handshake_max_retries`. The default of the client, `None`, waits without end.
- `MatrixBot` sets a time limit on the `matrix_client` session after the login. It is longer than the long poll of `/sync`. The two login requests (`whoami` and the first sync) have no time limit. The wait of `matrix_client` on HTTP 429 has no retry limit.
- `get_spoken_answer` blocks. It runs on the listener thread of `matrix_client`.
- An event that fails must not end the listener thread.
- All sends go through `MatrixBot.send_text`, which keeps the interval between sends.
- The server controls which message types the client can send. The bridge sends only `recognizer_loop:utterance`. Do not work around a denial.
- Post the server answer without changes. The fixed text `Error` is the only answer that the bridge writes.
- Do not print or log the access token.

## Tests
- A regression test must fail before the fix and pass after it.
- Do not skip a test because an optional dependency is missing.

## Pull requests
- Open a draft pull request against `dev`. Do not push to `dev` or `master`.
- Use conventional commits. Use `feat:` only for a change that a user can see.
- Keep floor pins only, with no lockfile. Do not add a GPL or AGPL dependency.
- Put an AI disclosure at the top of each pull request and issue that an agent writes.
- Do not edit `CHANGELOG.md` or `version.py`.
