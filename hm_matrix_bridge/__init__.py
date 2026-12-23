import json
import ssl
import time

from matrix_client.api import MatrixRequestError

from hm_matrix_bridge.matrixapi import MatrixBot
from hivemind_bus_client import HiveMessageBusClient
from hivemind_bus_client.identity import NodeIdentity
from ovos_hivemind_solver import HiveMindSolver
from ovos_utils.log import LOG

# Matrix homeservers answer a send with HTTP 429 and a retry_after_ms once a
# client sends too fast (M_LIMIT_EXCEEDED). Retry that same send a bounded
# number of times, waiting the server's own retry_after_ms; if it never
# recovers, drop the message instead of raising out of the event handler.
MAX_SEND_ATTEMPTS = 3
DEFAULT_RATE_LIMIT_WAIT_MS = 1000  # fallback when the server omits retry_after_ms

# the default of the client, None, waits without end for a server that is down
DEFAULT_HANDSHAKE_MAX_RETRIES = 10


class HiveMindMatrixBridge:
    platform = "HiveMindMatrixBridgeV0.2"

    def __init__(self, matrix_host, matrix_token, room_alias, bot_mention=None, greeting=None,
                 key=None, password=None, host=None, port=None, self_signed=False,
                 lang="en-us", handshake_max_retries=DEFAULT_HANDSHAKE_MAX_RETRIES,
                 identity=None):
        """Connect to HiveMind, then to Matrix.

        ``key``, ``password``, ``host`` and ``port`` default to the values that
        ``hivemind-client --app matrix-bridge set-identity`` stored, or to the
        shared identity when the bridge has none of its own.
        """
        # before Matrix, so that no message arrives without a server to ask
        self.solver = HiveMindSolver(config={"lang": lang})
        client = HiveMessageBusClient(key=key, password=password, host=host, port=port,
                                      useragent=self.platform, self_signed=self_signed,
                                      identity=identity or NodeIdentity(app_name="matrix-bridge"),
                                      websocket_ping_interval=10,
                                      websocket_ping_timeout=5)
        errors = []
        client.emitter.on("error", errors.append)
        try:
            client.connect(site_id="matrix", handshake_max_retries=handshake_max_retries)
        except RuntimeError as e:
            if errors and isinstance(errors[-1], ssl.SSLCertVerificationError):
                raise RuntimeError(
                    "the certificate of the HiveMind server was refused: "
                    f"{errors[-1].verify_message}. If the server has a self-signed "
                    "certificate, use --self-signed") from e
            raise
        self.solver.bind(client)
        # HiveMindSolver.connect registers these two, but has no retry limit
        client.on_mycroft("speak", self.solver._receive_answer)
        client.on_mycroft("ovos.utterance.handled", self.solver._end_of_response)
        LOG.info("== connected to HiveMind")
        self.bot = MatrixBot(matrix_host, matrix_token, room_alias, bot_mention, greeting)
        self.bot.on_message = self.handle_matrix_utterance
        LOG.info("== connected to Matrix")

    def handle_matrix_utterance(self, event):
        utt = event['content']['body']
        LOG.debug(f"{event['sender']}: {utt}")
        mention = self.bot.bot_mention
        if mention and mention not in utt:
            LOG.debug("bot not mentioned. ignoring")
            return

        if mention:
            LOG.debug("bot mentioned")
            utt = utt.replace(f"@{mention}", "") \
                .replace(f"{mention}:", "") \
                .replace(mention, "").strip()

        # TODO - lang detection plugin here
        room_id = self.bot.room.room_id
        context = {"session": {"session_id": f"matrix-{room_id}"}}
        LOG.debug(f"asking hivemind: {utt}")
        utterance = self.solver.get_spoken_answer(utt, context=context)
        LOG.info(f"HiveMind: {utterance}")
        self._send_text(utterance or "Error")

    def _send_text(self, text):
        """Send a reply through the paced bot send, with a bounded retry.

        ``bot.send_text`` keeps the interval between sends and reports a send
        the server holds. The retry loop stays for a 429 that reaches this
        layer as an exception; ``matrix_client`` itself sleeps and retries a
        429 inside ``_send``, so in practice this loop sees one only when that
        library changes.
        """
        for attempt in range(1, MAX_SEND_ATTEMPTS + 1):
            try:
                self.bot.send_text(text)
                return
            except MatrixRequestError as e:
                if e.code != 429:
                    raise
                if attempt == MAX_SEND_ATTEMPTS:
                    LOG.error(f"Matrix rate limit exceeded after {MAX_SEND_ATTEMPTS} "
                              "attempts, dropping message")
                    return
                wait_ms = DEFAULT_RATE_LIMIT_WAIT_MS
                try:
                    wait_ms = json.loads(e.content)["retry_after_ms"]
                except (TypeError, ValueError, KeyError):
                    pass
                LOG.warning(f"Matrix rate-limited us (attempt {attempt}/{MAX_SEND_ATTEMPTS}), "
                            f"retrying in {wait_ms}ms")
                time.sleep(wait_ms / 1000)
