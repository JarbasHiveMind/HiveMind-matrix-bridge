# HiveMind Matrix Bridge documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o "([a-z0-9-]*\.md)" docs/index.md | tr -d "()" | sort -u)
see: ../README.md
-->

With this bridge, the users of a Matrix room talk to a HiveMind server.

```mermaid
flowchart LR
    R[Matrix room] <--> B[HiveMind-matrix] <--> S[hivemind-core] <--> A[agent]
```

## Quickstart

On the bridge machine, install the bridge:

```bash
uv venv
. .venv/bin/activate
uv pip install --prerelease=allow HiveMind-matrix-bridge
```

The server needs an agent that answers. On the server, add a client for the bridge. The command prints the access key and the password:

```bash
hivemind-core add-client --name matrix-bridge --allow recognizer_loop:utterance
```

On the bridge machine, store them and start the bridge:

```bash
hivemind-client --app matrix-bridge set-identity \
  --key "<access key>" --password "<password>" --host ws://192.168.1.100
HiveMind-matrix run \
  --botname thehivebot \
  --matrixtoken "<access token>" \
  --matrixhost https://matrix.org \
  --room "#hivemind-bots:matrix.org"
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Matrix account](account.md) | The bot account, its token and the room |
| [Server setup](setup.md) | The full path from the server to the first answer |
| [Configuration](configuration.md) | Options, variables, identity file, message flow |
| [Container](container.md) | The bridge in Docker |
| [Troubleshooting](troubleshooting.md) | Errors and their repair |
