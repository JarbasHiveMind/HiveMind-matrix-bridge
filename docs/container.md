# Container
<!-- agent-hint
covers: how to build and run the Docker image
source: Dockerfile, hm_matrix_bridge/__main__.py
generated: no
verify: for v in $(grep -ohE "(MATRIX|HIVEMIND)_[A-Z_]+" docs/container.md | sort -u); do grep -qw -- "$v" Dockerfile hm_matrix_bridge/__main__.py || exit 1; done
see: configuration.md
-->

The `Dockerfile` of the repository makes an image of the bridge. This page tells you how to run it.

## Example

Write the file `bridge.env`. Do not put quotes around the values:

```text
MATRIX_TOKEN=<access token>
MATRIX_HOMESERVER=https://matrix.org
MATRIX_ROOM=#hivemind-bots:matrix.org
MATRIX_BOTNAME=thehivebot
HIVEMIND_ACCESS_KEY=<access key>
HIVEMIND_PASSWORD=<password>
HIVEMIND_HOST=192.168.1.100
HIVEMIND_PORT=5678
```

Build the image and start the container:

```bash
docker build -t hivemind-matrix-bridge .
docker run -d --env-file bridge.env -v matrix-bridge:/config hivemind-matrix-bridge
```

The build installs the latest release of the bridge from PyPI, prereleases included. It does not install the source of your folder.

## Variables

| Variable | Default in the image | Effect |
| :--- | :--- | :--- |
| `MATRIX_HOMESERVER` | none, required | Homeserver URL |
| `MATRIX_TOKEN` | none, required | Access token of the bot account |
| `MATRIX_ROOM` | `#hivemind:localhost` | Room that the bridge joins |
| `MATRIX_BOTNAME` | `hivemind-bot` | Name that triggers the bot. An empty value makes the bot answer each message |
| `HIVEMIND_ACCESS_KEY` | none | HiveMind access key |
| `HIVEMIND_PASSWORD` | none | HiveMind password |
| `HIVEMIND_HOST` | none | HiveMind host |
| `HIVEMIND_PORT` | none | HiveMind port. Set it |
| `HIVEMIND_LANG` | `en-us` | Language of the messages in the room |

The image sets `XDG_CONFIG_HOME` to `/config`. The bridge keeps its identity and the pinned key of the server there. Keep `/config` in a volume.

The container has no setting for `--self-signed`. Extra arguments of `docker run` do not reach the command.

---
[← Configuration](configuration.md) · [Home](index.md) · [Troubleshooting →](troubleshooting.md)
