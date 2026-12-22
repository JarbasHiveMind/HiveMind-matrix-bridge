# Troubleshooting
<!-- agent-hint
covers: the errors that the bridge and the server show, and their repair
source: hm_matrix_bridge/__init__.py, hm_matrix_bridge/matrixapi.py
generated: no
verify: for f in $(grep -ohE -- "--[a-z][a-z-]*" docs/troubleshooting.md | sort -u); do grep -qF -- "\"$f\"" hm_matrix_bridge/__main__.py || case $f in --app|--shared|--name|--allow|--allow-weak-password|--access-key|--prerelease|--key|--password|--host|--port|--publish) ;; *) exit 1;; esac; done
see: configuration.md
-->

Each section starts with what you see.

## `HiveMind refused this identity: invalid api key`

The access key is wrong, or the server does not know it. Give the bridge the access key that `add-client` printed for it. `hivemind-core list-clients` on the server lists the registered clients.

## `NodeIdentity not set` or `host not set`

The shared identity file has no key, password or host. Run `hivemind-client --shared set-identity`. See [Server setup](setup.md).

## `refusing to write a private key beside the shared` identity

You ran `set-identity` without `--shared`. Add `--shared`.

## The bridge logs `connected to Matrix` and then stops

The server does not answer, or the password is wrong. The connection has no retry limit ([issue 60](https://github.com/JarbasHiveMind/HiveMind-matrix-bridge/issues/60)). Check the host, the port and the password.

## The room shows `Error`

The server sent no `speak` in time. Check that the server allows `recognizer_loop:utterance` for the client. Check that its agent answers.

## The bot ignores a message

With `--botname`, the message must contain the name with the same letters and case.

## The bot answers its own replies

With `--botname`, a reply that contains the name triggers the bot again ([issue 61](https://github.com/JarbasHiveMind/HiveMind-matrix-bridge/issues/61)). Select a name that a reply does not contain.

## `Invalid Node ID!` from `allow-msg`

`allow-msg` and `reset-noise-pin` accept a node ID or an access key. They do not accept a client name. `hivemind-core list-clients` shows the node IDs.

## The server refuses the client key

The server records the key of a client on the first connection. A client with a new identity file has a new key. Remove the recorded key on the server, then start the bridge again. `hivemind-core list-clients` shows the node ID of the client:

```bash
hivemind-core reset-noise-pin "<node id>"
```

## The client refuses the server key

The client records the key of the server on the first connection. If you install the server again, remove the recorded key on the bridge machine:

```bash
hivemind-client --shared forget-server
```

---
[← Configuration](configuration.md) · [Home](index.md)
