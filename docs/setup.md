# Server setup
<!-- agent-hint
covers: the steps from a server with no clients to the first answer in the room
source: hm_matrix_bridge/__main__.py, hm_matrix_bridge/__init__.py
generated: no
verify: for f in $(grep -ohE -- "--[a-z][a-z-]*" docs/setup.md | sort -u); do grep -qF -- "\"$f\"" hm_matrix_bridge/__main__.py || case $f in --app|--name|--allow|--allow-weak-password|--prerelease) ;; *) exit 1;; esac; done
see: configuration.md
-->

This page takes you from a server with no clients to an answer in a Matrix room.

## Example

On the server, add a client for the bridge:

```bash
hivemind-core add-client --name matrix-bridge --allow recognizer_loop:utterance
```

On the bridge machine, store the credentials and start the bridge:

```bash
hivemind-client --app matrix-bridge set-identity \
  --key "<access key>" --password "<password>" --host ws://192.168.1.100
HiveMind-matrix run \
  --botname thehivebot \
  --matrixtoken "<access token>" \
  --matrixhost https://matrix.org \
  --room "#hivemind-bots:matrix.org"
```

## Steps

1. Install [hivemind-core](https://github.com/JarbasHiveMind/HiveMind-core) on the server. Use Python 3.11 or later. Install the prerelease.

   ```bash
   uv venv
   . .venv/bin/activate
   uv pip install --prerelease=allow hivemind-core
   ```

2. Give the server an agent. The agent answers the messages. The default agent is OpenVoiceOS, with its message bus at `127.0.0.1:8181`. Start OpenVoiceOS first, or select another agent. See [Install and run a server](https://github.com/JarbasHiveMind/HiveMind-core/blob/dev/docs/install-and-run.md). With no agent that answers, the bot posts `Error`.

3. Start the server.

   ```bash
   hivemind-core listen
   ```

4. Add the client with `add-client`, as in the example. The command prints the node ID, the access key and the password. A client can send only the message types that the server allows. The bridge sends one type, `recognizer_loop:utterance`.

   For a client that exists, give its node ID or its access key to `allow-msg`. `hivemind-core list-clients` shows the node IDs. The server does not accept the client name here:

   ```bash
   hivemind-core allow-msg recognizer_loop:utterance "<node id>"
   ```

   If you give your own `--password` to `add-client`, make it long. The server refuses a password that is easy to guess.

5. Get the bot account and the room. See [Matrix account](account.md).

6. Install the bridge on the bridge machine.

   ```bash
   uv venv
   . .venv/bin/activate
   uv pip install --prerelease=allow HiveMind-matrix-bridge
   ```

7. Store the credentials of the client.

   ```bash
   hivemind-client --app matrix-bridge set-identity \
     --key "<access key>" --password "<password>" --host ws://192.168.1.100
   ```

   `set-identity` stores port 5678 in a file that holds no port. If your server uses another port, add `--port`.

8. Start the bridge.

   ```bash
   HiveMind-matrix run \
     --botname thehivebot \
     --matrixtoken "<access token>" \
     --matrixhost https://matrix.org \
     --room "#hivemind-bots:matrix.org"
   ```

   The bridge connects to the server first. It logs `== connected to HiveMind` and then `== connected to Matrix`.

9. In the room, write `thehivebot what time is it?`.

---
[← Matrix account](account.md) · [Home](index.md) · [Configuration →](configuration.md)
