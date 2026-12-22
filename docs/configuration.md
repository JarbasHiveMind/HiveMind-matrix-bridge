# Configuration
<!-- agent-hint
covers: each option of the command, the identity file and the message flow
source: hm_matrix_bridge/__main__.py, hm_matrix_bridge/__init__.py, hm_matrix_bridge/matrixapi.py
generated: no
verify: for f in $(grep -ohE -- "--[a-z][a-z-]*" docs/configuration.md | sort -u); do grep -qF -- "\"$f\"" hm_matrix_bridge/__main__.py || case $f in --app|--shared|--name|--allow|--allow-weak-password|--access-key|--prerelease|--key|--password|--host|--port|--publish) ;; *) exit 1;; esac; done
see: troubleshooting.md
-->

This page lists the options of `HiveMind-matrix run` and tells you how a message moves through the bridge.

## Example

```bash
HiveMind-matrix run \
  --botname thehivebot \
  --matrixtoken "<access token>" \
  --matrixhost https://matrix.org \
  --room "#hivemind-bots:matrix.org"
```

## Options

| Option | Default | Effect |
| :--- | :--- | :--- |
| `--botname` | none | The name that triggers the bot |
| `--matrixtoken` | none | Access token of the bot account |
| `--matrixhost` | `https://matrix.org` | Homeserver URL |
| `--room` | `#hivemind-bots:matrix.org` | Room that the bridge joins |

The command logs at `DEBUG` level. The log shows the text of the messages.

## Server connection

The command has no options for the server connection ([issue 60](https://github.com/JarbasHiveMind/HiveMind-matrix-bridge/issues/60)). The HiveMind client reads the key, the password, the host and the port from `~/.config/hivemind/_identity.json`.

That file is shared by the applications of one user. To give the bridge its own identity, set `XDG_CONFIG_HOME` for `set-identity` and for the bridge:

```bash
export XDG_CONFIG_HOME=/srv/matrix-bridge
hivemind-client --shared set-identity \
  --key "<access key>" --password "<password>" --host ws://192.168.1.100
HiveMind-matrix run \
  --botname thehivebot \
  --matrixtoken "<access token>" \
  --matrixhost https://matrix.org \
  --room "#hivemind-bots:matrix.org"
```

## Message flow

```mermaid
sequenceDiagram
    participant U as Room member
    participant B as Bridge
    participant S as hivemind-core
    U->>B: message with the bot name
    B->>S: recognizer_loop:utterance
    S->>B: speak (one or more)
    B->>U: reply in the room
```

- With `--botname`, the bridge takes each text message that contains the name. It removes `@name`, `name:` and `name` from the text.
- Without `--botname`, the bridge takes each text message that another account sends.
- The utterance has the session id `matrix-<room id>` and the language `en-us`. The command has no option for the language ([issue 60](https://github.com/JarbasHiveMind/HiveMind-matrix-bridge/issues/60)).
- The bridge waits up to 5 seconds for a `speak`. It then waits while more `speak` messages arrive, and joins them with line breaks.
- If no `speak` arrives, the bridge posts the text `Error`.
- The bridge sends at most one message each second to Matrix. It handles one message at a time.

---
[← Server setup](setup.md) · [Home](index.md) · [Troubleshooting →](troubleshooting.md)
