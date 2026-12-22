# Server setup
<!-- agent-hint
covers: the steps from a new server to the first reply in the room
source: hm_matrix_bridge/__main__.py, hm_matrix_bridge/__init__.py
generated: no
verify: for f in $(grep -ohE -- "--[a-z][a-z-]*" docs/setup.md | sort -u); do grep -qF -- "\"$f\"" hm_matrix_bridge/__main__.py || case $f in --app|--shared|--name|--allow|--allow-weak-password|--access-key|--prerelease|--key|--password|--host|--port|--publish) ;; *) exit 1;; esac; done
see: configuration.md
-->

This page takes you from a server with no clients to a reply in a Matrix room.

## Example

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

## Steps

1. Install [hivemind-core](https://github.com/JarbasHiveMind/HiveMind-core) on the server, then start it. Its documentation tells you how to select the agent that answers.

   ```bash
   uv pip install --prerelease=allow hivemind-core
   hivemind-core listen
   ```

2. Add the client with `add-client`, as in the example. A client can send only the message types that the server allows. The bridge sends one type, `recognizer_loop:utterance`.

   For a client that exists, give its node ID or its access key. `add-client` prints the node ID, and `hivemind-core list-clients` shows it. The server does not accept the client name here:

   ```bash
   hivemind-core allow-msg recognizer_loop:utterance "<node id>"
   ```

   If you give your own `--password` to `add-client`, make it long. The server refuses a password that is easy to guess.

3. Get the bot account and the room. See [Matrix account](account.md).

4. Install the bridge.

   ```bash
   uv pip install --prerelease=allow HiveMind-matrix-bridge
   ```

5. Store the server credentials in the shared identity file. The bridge reads only this file, and the command has no option for the credentials.

   ```bash
   hivemind-client --shared set-identity \
     --key "<access key>" --password "<password>" --host ws://192.168.1.100
   ```

   Without `--shared` or `--app`, `set-identity` refuses to create the file. If your server does not use port 5678, add `--port`.

6. Start the bridge.

   ```bash
   HiveMind-matrix run \
     --botname thehivebot \
     --matrixtoken "<access token>" \
     --matrixhost https://matrix.org \
     --room "#hivemind-bots:matrix.org"
   ```

   The bridge logs `== connected to Matrix` and then `== connected to HiveMind`.

7. In the room, write `thehivebot what time is it?`.

---
[← Matrix account](account.md) · [Home](index.md) · [Configuration →](configuration.md)
