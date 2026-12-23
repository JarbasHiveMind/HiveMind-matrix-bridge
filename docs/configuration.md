# Configuration
<!-- agent-hint
covers: each option of the command, the identity file and the message flow
source: hm_matrix_bridge/__main__.py, hm_matrix_bridge/__init__.py, hm_matrix_bridge/matrixapi.py
generated: no
verify: for f in $(grep -o 'click.option("--[a-z-]*' hm_matrix_bridge/__main__.py | cut -d'"' -f2); do grep -qF -- "\`$f\`" docs/configuration.md || exit 1; done
see: troubleshooting.md
-->

This page lists the options of `HiveMind-matrix run` and tells you how a message moves through the bridge.

## Example

```bash
export MATRIX_TOKEN="<access token>"
export HIVEMIND_ACCESS_KEY="<access key>"
export HIVEMIND_PASSWORD="<password>"
HiveMind-matrix run \
  --botname thehivebot \
  --room "#hivemind-bots:matrix.org" \
  --host ws://192.168.1.100 \
  --port 5678
```

## Options

| Option | Variable | Default | Effect |
| :--- | :--- | :--- | :--- |
| `--botname` | none | none | The name that triggers the bot |
| `--matrixtoken` | `MATRIX_TOKEN` | none, required | Access token of the bot account |
| `--matrixhost` | none | `https://matrix.org` | Homeserver URL |
| `--room` | none | `#hivemind-bots:matrix.org` | Room that the bridge joins |
| `--key` | `HIVEMIND_ACCESS_KEY` | identity file | HiveMind access key |
| `--password` | `HIVEMIND_PASSWORD` | identity file | HiveMind password |
| `--host` | `HIVEMIND_HOST` | identity file | HiveMind host. The command adds `ws://` to a host with no scheme |
| `--port` | `HIVEMIND_PORT` | identity file | HiveMind port |
| `--self-signed` | none | off | Do not verify the TLS certificate of the server |
| `--lang` | `HIVEMIND_LANG` | `en-us` | Language of the messages in the room |

An option has priority over its variable. Both have priority over the identity file.

For a server with TLS, give a `wss://` host. Use `--self-signed` only for a certificate that no authority signed.

The command logs at `DEBUG` level. The log shows the text of the messages.

## Identity file

The bridge has its own identity file, `~/.config/hivemind/matrix-bridge/_identity.json`. Write it with `hivemind-client --app matrix-bridge set-identity`. The variable `XDG_CONFIG_HOME` replaces `~/.config`.

When that file does not exist and `~/.config/hivemind/_identity.json` exists, the bridge reads that shared file and logs a warning.

The bridge keeps the pinned key of the server in the identity file that it reads. Keep that folder.

If no identity file holds a port, give `--port`. The server listens on port 5678 by default, but the bridge does not select that port itself.

## Message flow

```mermaid
sequenceDiagram
    participant U as Room member
    participant B as Bridge
    participant S as hivemind-core
    U->>B: message with the bot name
    B->>S: recognizer_loop:utterance
    S->>B: speak (one or more)
    B->>U: answer in the room
```

- The bridge takes text messages (`m.text`) from other accounts. It does not answer its own messages.
- The bridge does not answer a message that was sent before it started.

The text of the message:

- With `--botname`, the message must contain the name. The bridge removes `@name`, `name:` and `name` from the text.
- Without `--botname`, the bridge takes each text message.
- The utterance has the session id `matrix-<room id>` and the language of `--lang`.

The answer:

- The bridge waits for the answer in periods of 5 seconds. It stops at the end of the turn (`ovos.utterance.handled`), or after a period with no `speak`.
- The bridge joins the `speak` texts with line breaks. With no `speak`, it posts the text `Error`.

The connection to Matrix:

- The bridge sends at most one message each second to Matrix. It handles one message at a time.
- If a sync with Matrix fails, the bridge tries again. If Matrix refuses the token, the command ends.

---
[← Server setup](setup.md) · [Home](index.md) · [Container →](container.md)
