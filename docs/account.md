# Matrix account
<!-- agent-hint
covers: how to get the bot account, its access token and the room
source: hm_matrix_bridge/matrixapi.py, hm_matrix_bridge/__main__.py
generated: no
verify: for f in $(grep -ohE -- "--[a-z][a-z-]*" docs/account.md | sort -u); do grep -qF -- "\"$f\"" hm_matrix_bridge/__main__.py || exit 1; done
see: setup.md
-->

The bridge logs in to Matrix with an access token. This page tells you how to get the token and which room to use.

## Get the token

Register an account for the bot on a homeserver. You can use a public homeserver such as `matrix.org`, or run your own. Then get the token in one of these ways:

- In Element, sign in as the bot. Open **Settings**, then **Help & About**, then **Advanced**, and copy the access token.
- Call the login API of the homeserver. The response contains `access_token`:

  ```bash
  curl -XPOST 'https://matrix.org/_matrix/client/v3/login' -d '{
    "type": "m.login.password",
    "identifier": {"type": "m.id.user", "user": "thehivebot"},
    "password": "<bot password>"
  }'
  ```

The token gives full control of the bot account. If it becomes public, sign out that session.

Give the token to `--matrixtoken`, or set the variable `MATRIX_TOKEN`. The variable keeps the token out of the process list. The bridge removes white space inside the token.

## The room

Give the room alias to `--room`, for example `#hivemind-bots:matrix.org`. The bridge joins the room at start. For a room that needs an invite, invite the bot account first.

Always give `--room`. The default is the public room `#hivemind-bots:matrix.org`.

The bridge does not read encrypted messages. Use a room without end-to-end encryption.

## Who can reach the server

Each member of the room can send utterances to your server. The command has no option to limit the senders.

---
[Home](index.md) · [Server setup →](setup.md)
