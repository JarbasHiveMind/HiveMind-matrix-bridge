# HiveMind Matrix Bridge
<!-- agent-hint
covers: what the bridge is, how to install it and one quickstart
source: hm_matrix_bridge/__main__.py, pyproject.toml
generated: no
verify: for f in $(grep -ohE -- "--[a-z][a-z-]*" README.md | sort -u); do grep -qF -- "\"$f\"" hm_matrix_bridge/__main__.py || case $f in --app|--shared|--name|--allow|--allow-weak-password|--access-key|--prerelease|--key|--password|--host|--port|--publish) ;; *) exit 1;; esac; done
see: docs/index.md
-->

This bridge connects a [Matrix](https://matrix.org) room to a [HiveMind](https://github.com/JarbasHiveMind/HiveMind-core) server (`hivemind-core`). A user mentions the bot in the room. The bridge sends the text to the server, and posts the spoken reply in the room. The bridge is a HiveMind satellite.

```text
Matrix room  <->  HiveMind-matrix  <->  hivemind-core
```

## Requirements

- Python 3.10 or later.
- A `hivemind-core` server that the bridge can reach.
- A Matrix account for the bot, with its access token. See [Matrix account](docs/account.md).
- A room without end-to-end encryption.

## Install

```bash
uv pip install --prerelease=allow HiveMind-matrix-bridge
```

## Quickstart

On the server, add a client for the bridge. The command makes the access key and the password:

```bash
hivemind-core add-client --name matrix-bridge --allow recognizer_loop:utterance
```

```text
Database backend: SQLiteDB
Credentials added to database!

Node ID: 1
Admin Privileges: False
Friendly Name: matrix-bridge
Access Key: 59bde3a32b65043f7e36efd80045cc98
Password: d9b215161055b371dec75f278d52db75
Allowed Message Types: recognizer_loop:utterance
```

On the bridge machine, store the credentials and start the bridge:

```bash
hivemind-client --shared set-identity \
  --key "<access key>" --password "<password>" --host ws://192.168.1.100
HiveMind-matrix run \
  --botname thehivebot \
  --matrixtoken "<access token>" \
  --matrixhost https://matrix.org \
  --room "#hivemind-bots:matrix.org"
```

In the room, write `thehivebot what time is it?`.

The `run` command prints the access token to standard output ([issue 59](https://github.com/JarbasHiveMind/HiveMind-matrix-bridge/issues/59)). Protect the logs of the bridge.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Index](docs/index.md) | The reading order |
| [Matrix account](docs/account.md) | The bot account, its token and the room |
| [Server setup](docs/setup.md) | The full path from the server to the first reply |
| [Configuration](docs/configuration.md) | Options, identity file, message flow |
| [Troubleshooting](docs/troubleshooting.md) | Errors and their repair |

## License

Apache 2.0. See [LICENSE](LICENSE). `pyproject.toml` names MIT ([issue 63](https://github.com/JarbasHiveMind/HiveMind-matrix-bridge/issues/63)).
