# HiveMind Matrix Bridge
<!-- agent-hint
covers: what the bridge is, how to install it and one quickstart
source: hm_matrix_bridge/__main__.py, pyproject.toml
generated: no
verify: for f in $(grep -ohE -- "--[a-z][a-z-]*" README.md | sort -u); do grep -qF -- "\"$f\"" hm_matrix_bridge/__main__.py || case $f in --app|--name|--allow|--prerelease) ;; *) exit 1;; esac; done
see: docs/index.md
-->

This bridge connects a [Matrix](https://matrix.org) room to a [HiveMind](https://github.com/JarbasHiveMind/HiveMind-core) server (`hivemind-core`). A user writes the name of the bot in the room. The bridge sends the text to the server, and posts the spoken answer in the room. The bridge is a HiveMind satellite.

```text
Matrix room  <->  HiveMind-matrix  <->  hivemind-core  <->  agent
```

## Requirements

- Python 3.10 or later.
- A `hivemind-core` server with an agent that answers. See [Server setup](docs/setup.md).
- A Matrix account for the bot, with its access token. See [Matrix account](docs/account.md).
- A room without end-to-end encryption.

## Install

```bash
uv venv
. .venv/bin/activate
uv pip install --prerelease=allow HiveMind-matrix-bridge
```

Install the prerelease. The stable release 0.1.1 does not have the connection options that these pages describe.

## Quickstart

On the server, add a client for the bridge:

```bash
hivemind-core add-client --name matrix-bridge --allow recognizer_loop:utterance
```

The command prints the access key and the password of the client.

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

In the room, write `thehivebot what time is it?`.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Index](docs/index.md) | The reading order |
| [Matrix account](docs/account.md) | The bot account, its token and the room |
| [Server setup](docs/setup.md) | The full path from the server to the first answer |
| [Configuration](docs/configuration.md) | Options, variables, identity file, message flow |
| [Container](docs/container.md) | The bridge in Docker |
| [Troubleshooting](docs/troubleshooting.md) | Errors and their repair |
| [HiveMind community docs: Matrix Bridge](https://jarbashivemind.github.io/HiveMind-community-docs/integrations/matrix/) | The bridge in the HiveMind documentation |

## License

Apache 2.0. See [LICENSE](LICENSE). `pyproject.toml` names MIT ([issue 63](https://github.com/JarbasHiveMind/HiveMind-matrix-bridge/issues/63)).
