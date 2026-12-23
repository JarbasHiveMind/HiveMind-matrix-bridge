# Troubleshooting
<!-- agent-hint
covers: the errors that the bridge and the server show, and their repair
source: hm_matrix_bridge/__init__.py, hm_matrix_bridge/__main__.py, hm_matrix_bridge/matrixapi.py
generated: no
verify: for s in "the certificate of the HiveMind server was refused" "Bad username or token" "Bad username or password" "Verify server details." "Matrix refused the access token" "the Matrix listener stopped" "the homeserver held this send"; do grep -qF -- "$s" docs/troubleshooting.md && grep -rqF --include=*.py -- "$s" hm_matrix_bridge || exit 1; done
see: configuration.md
-->

Each section starts with what you see.

## `NodeIdentity not set` or `host not set`

The bridge found no key, password or host. Run `hivemind-client --app matrix-bridge set-identity`, or give `--key`, `--password` and `--host`. See [Configuration](configuration.md#identity-file).

## `refusing to write a private key beside the shared` identity

You ran `set-identity` without `--app`. Add `--app matrix-bridge`.

## `HiveMind refused this identity: invalid api key`

The access key is wrong, or the server does not know it. Give the bridge the access key that `add-client` printed for it. `hivemind-core list-clients` on the server lists the clients.

## `the password is wrong`

Give the bridge the password that `add-client` printed for its access key. An older `hivemind-bus-client` reports `timed out waiting for handshake` for this error.

## `timed out waiting for handshake`

The server did not answer after 10 retries. Check that `hivemind-core listen` runs. Check the host and the port. If no identity file holds a port, give `--port`.

## `the certificate of the HiveMind server was refused`

If the server has a self-signed certificate, add `--self-signed`.

## `server Noise static key CHANGED`

The bridge records the key of the server on the first connection. If you did not install the server again, check which machine answers at that address. If you did, remove the recorded key on the bridge machine:

```bash
hivemind-client --app matrix-bridge forget-server
```

If the bridge gets its host or its port from options or variables, give the same values here with `--host` and `--port`.

## The server log shows `client Noise static key contradicts the pinned key`

The server records the key of a client on the first connection. A bridge with another identity file has another key. This also occurs when the bridge used the shared identity file with the same access key and then gets its own file. Remove the recorded key on the server, then start the bridge again:

```bash
hivemind-core reset-noise-pin "<node id>"
```

## `Invalid Node ID!` from `allow-msg` or `reset-noise-pin`

These commands accept a node ID or an access key. They do not accept a client name. `hivemind-core list-clients` shows the node IDs.

## The Matrix login fails

| The bridge shows | Exit code | Check |
| :--- | :--- | :--- |
| `Bad username or password` | 2 | The token and the account |
| `Bad username or token` | 3 | The token |
| `Verify server details.` | 4 | The homeserver |
| `No scheme in homeserver url` | 1 | `--matrixhost` starts with `http://` or `https://` |
| `Something went wrong in GET requesting` | 1 | The scheme and the host name of `--matrixhost`, and the network |

## `Matrix refused the access token`, then `the Matrix listener stopped`

The token is not valid after the start, for example after a sign-out. Get a token and start the bridge again. See [Matrix account](account.md).

## The room shows `Error`

The bridge got no `speak` in time. Read the server log:

| The server log shows | Repair |
| :--- | :--- |
| `policy denied 'recognizer_loop:utterance'` | Run `allow-msg` for the client. See [Server setup](setup.md) |
| `the agent bus is unreachable` | Start the agent of the server |

If the log shows neither line, check that the agent answers within 5 seconds.

## The bot ignores a message

- With `--botname`, the message must contain the name with the same letters and case.
- The message must be a text message in a room without encryption.
- The bridge does not answer a message that was sent before it started.

## `the homeserver held this send`

The homeserver limits the rate of the bot. The bridge receives no message while it waits. The command has no option for the send rate.

---
[← Container](container.md) · [Home](index.md)
