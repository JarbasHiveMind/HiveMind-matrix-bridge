# The command reads the Matrix token and the HiveMind connection from the
# environment: MATRIX_TOKEN, HIVEMIND_ACCESS_KEY, HIVEMIND_PASSWORD,
# HIVEMIND_HOST, HIVEMIND_PORT and HIVEMIND_LANG. The key and the password come
# from `hivemind-core add-client`. The bridge makes its own keys in /config on
# the first run, so keep /config in a volume.
FROM python:3.14-slim

ENV PIP_NO_CACHE_DIR=1
RUN pip install --no-cache-dir --pre --upgrade "hivemind-matrix-bridge"

ENV XDG_CONFIG_HOME=/config \
    MATRIX_BOTNAME=hivemind-bot \
    MATRIX_ROOM="#hivemind:localhost"

ENTRYPOINT ["sh", "-c", "exec HiveMind-matrix run \
  --botname \"$MATRIX_BOTNAME\" \
  --matrixhost \"$MATRIX_HOMESERVER\" \
  --room \"$MATRIX_ROOM\""]
