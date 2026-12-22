"""The bridge against a local stand-in for a Matrix homeserver.

The stand-in serves the four endpoints of the Client-Server API that the
bridge uses. As a homeserver does, it sends each message of the bot back to
the bot in the next ``/sync`` response.
"""
import json
import queue
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import MagicMock, patch

import pytest

from hm_matrix_bridge.__main__ import main

TOKEN = "not-a-real-token"
BOT = "@thehivebot:example.org"
ALICE = "@alice:example.org"
ROOM = "!room:example.org"
ALIAS = "#hivemind-bots:example.org"


class Homeserver:
    def __init__(self):
        self.timeline = queue.Queue()
        self.sent = queue.Queue()
        self.tokens = set()
        self._http = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.url = f"http://127.0.0.1:{self._http.server_port}"
        threading.Thread(target=self._http.serve_forever, daemon=True).start()

    def post(self, sender, body):
        self.timeline.put({"type": "m.room.message", "sender": sender,
                           "content": {"msgtype": "m.text", "body": body}})

    def close(self):
        self._http.shutdown()
        self._http.server_close()

    def _sync(self):
        try:
            events = [self.timeline.get(timeout=0.2)]
        except queue.Empty:
            return {"next_batch": "s"}
        return {"next_batch": "s", "rooms": {"join": {ROOM: {
            "timeline": {"events": events, "prev_batch": "p"}}}}}

    def _handler(homeserver):
        class Handler(BaseHTTPRequestHandler):
            def answer(self):
                body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                homeserver.tokens.add(self.headers["Authorization"])
                path = self.path.removeprefix("/_matrix/client/r0")
                if path == "/account/whoami":
                    reply = {"user_id": BOT}
                elif path.startswith("/sync"):
                    reply = homeserver._sync()
                elif path.startswith("/join/"):
                    reply = {"room_id": ROOM}
                elif re.match("/rooms/[^/]+/send/", path):
                    text = json.loads(body)["body"]
                    homeserver.post(BOT, text)
                    homeserver.sent.put(text)
                    reply = {"event_id": "$e"}
                else:
                    return self.send_error(404)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(reply).encode())

            do_GET = do_PUT = do_POST = answer

            def log_message(self, *args):
                pass

        return Handler


@pytest.fixture
def homeserver():
    homeserver = Homeserver()
    yield homeserver
    homeserver.close()


def _run(homeserver, token, *args):
    """Run the command until it is ready. Return the bridge and its solver."""
    bridges = []
    solver = MagicMock()
    solver.get_spoken_answer.side_effect = \
        lambda utt, context: f"thehivebot heard: {utt}"

    from hm_matrix_bridge import HiveMindMatrixBridge

    def build(**kwargs):
        bridges.append(HiveMindMatrixBridge(**kwargs))
        return bridges[-1]

    with patch("hm_matrix_bridge.HiveMindSolver", return_value=solver), \
            patch("hm_matrix_bridge.__main__.HiveMindMatrixBridge", build), \
            patch("hm_matrix_bridge.__main__.wait_for_exit_signal"):
        main(["run", "--matrixhost", homeserver.url, "--matrixtoken", token,
              "--room", ALIAS, *args], standalone_mode=False)
    bridges[0].bot.min_send_interval = 0
    return bridges[0], solver


@pytest.mark.parametrize("token", [TOKEN, TOKEN + "\r\n"])
def test_run_does_not_write_the_token(homeserver, capfd, token):
    bridge, _ = _run(homeserver, token)
    bridge.bot.client.should_listen = False

    assert homeserver.tokens == {f"Bearer {TOKEN}"}
    out, err = capfd.readouterr()
    assert TOKEN not in out + err


@pytest.mark.parametrize("args", [["--botname", "thehivebot"], []])
def test_the_bot_does_not_answer_its_own_reply(homeserver, args):
    bridge, solver = _run(homeserver, TOKEN, *args)

    homeserver.post(ALICE, "thehivebot what time is it")
    first = homeserver.sent.get(timeout=20)
    # the reply holds the name of the bot, and it is in the timeline before this
    homeserver.post(ALICE, "thehivebot good night")
    second = homeserver.sent.get(timeout=20)
    bridge.bot.client.should_listen = False

    name = "" if args else "thehivebot "
    assert first == f"thehivebot heard: {name}what time is it"
    assert second == f"thehivebot heard: {name}good night"
    assert [c.args[0] for c in solver.get_spoken_answer.call_args_list] == [
        f"{name}what time is it", f"{name}good night"]
