"""The bridge against a local stand-in for a Matrix homeserver.

The stand-in serves the four endpoints of the Client-Server API that the
bridge uses. As a homeserver does, it sends each message of the bot back to
the bot in the next ``/sync`` response.
"""
import json
import queue
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from hm_matrix_bridge import HiveMindMatrixBridge, matrixapi
from hm_matrix_bridge.__main__ import main

TOKEN = "not-a-real-token"
BOT = "@thehivebot:example.org"
ALICE = "@alice:example.org"
ROOM = "!room:example.org"
ALIAS = "#hivemind-bots:example.org"


def _message(sender, body):
    return {"type": "m.room.message", "sender": sender,
            "content": {"msgtype": "m.text", "body": body}}


class Homeserver:
    def __init__(self, history=()):
        """``history`` is in the room before the bot joins for the first time."""
        self.history = [_message(ALICE, body) for body in history]
        self.failures = queue.Queue()
        self.bot_is_member = False
        self.timeline = queue.Queue()
        self.sent = queue.Queue()
        self.tokens = set()
        self._http = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.url = f"http://127.0.0.1:{self._http.server_port}"
        threading.Thread(target=self._http.serve_forever, daemon=True).start()

    def post(self, sender, body):
        self.timeline.put([_message(sender, body)])

    def close(self):
        self._http.shutdown()
        self._http.server_close()

    def _sync(self):
        try:
            events = self.timeline.get(timeout=0.2)
        except queue.Empty:
            return {"next_batch": "s"}
        self.bot_is_member = True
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
                elif path.startswith("/sync") and not homeserver.failures.empty():
                    status, body = homeserver.failures.get()
                    self.send_response(status)
                    self.end_headers()
                    self.wfile.write(body)
                    return
                elif path.startswith("/sync"):
                    reply = homeserver._sync()
                elif path.startswith("/join/"):
                    if not homeserver.bot_is_member:
                        homeserver.timeline.put(homeserver.history + [
                            {"type": "m.room.member", "sender": BOT, "state_key": BOT,
                             "content": {"membership": "join"}}])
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
            patch("hm_matrix_bridge.HiveMessageBusClient"), \
            patch("hm_matrix_bridge.__main__.HiveMindMatrixBridge", build), \
            patch("threading.Thread.join", side_effect=KeyboardInterrupt):
        main(["run", "--matrixhost", homeserver.url, "--matrixtoken", token,
              "--room", ALIAS, *args], standalone_mode=False)
    bridges[0].bot.min_send_interval = 0
    return bridges[0], solver


@pytest.mark.parametrize("token", [TOKEN, TOKEN + "\r\n", TOKEN[:5] + "\r\n " + TOKEN[5:]])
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


@pytest.fixture
def ask(homeserver):
    """Ask through the room, and return the question that HiveMind gets."""
    bridge, solver = _run(homeserver, TOKEN)

    def ask(text):
        homeserver.post(ALICE, text)
        assert homeserver.sent.get(timeout=20) == f"thehivebot heard: {text}"
        return [c.args[0] for c in solver.get_spoken_answer.call_args_list]

    ask.bridge = bridge
    yield ask
    bridge.bot.client.should_listen = False


@pytest.mark.parametrize("event, errors", [
    pytest.param({"type": "m.room.message", "sender": ALICE, "content": {}}, 0,
                 id="deleted message"),
    pytest.param({"type": "m.room.message", "sender": ALICE,
                  "content": {"msgtype": "m.text"}}, 1, id="text message with no body"),
    pytest.param({"type": "m.room.member", "sender": ALICE, "state_key": ALICE,
                  "content": {"membership": "join"}}, 0, id="join with no display name"),
])
def test_the_bridge_answers_after_an_incomplete_event(homeserver, ask, event, errors):
    with patch.object(matrixapi.LOG, "exception") as log:
        # one sync holds both, and an error must not lose the second
        homeserver.timeline.put([event, _message(ALICE, "what time is it")])
        assert homeserver.sent.get(timeout=20) == "thehivebot heard: what time is it"
    assert log.call_count == errors


def test_messages_from_before_the_first_join_get_no_answer():
    homeserver = Homeserver(history=["old one", "old two"])
    try:
        bridge, solver = _run(homeserver, TOKEN)
        homeserver.post(ALICE, "new one")
        assert homeserver.sent.get(timeout=20) == "thehivebot heard: new one"
        bridge.bot.client.should_listen = False
        assert [c.args[0] for c in solver.get_spoken_answer.call_args_list] == ["new one"]
    finally:
        homeserver.close()


def test_a_member_of_the_room_does_not_wait_for_a_message(homeserver):
    """The first sync of a member has the room, and the join gives no event."""
    homeserver.timeline.put([_message(ALICE, "old one")])
    bridge, solver = _run(homeserver, TOKEN)
    homeserver.post(ALICE, "new one")
    assert homeserver.sent.get(timeout=20) == "thehivebot heard: new one"
    bridge.bot.client.should_listen = False
    assert [c.args[0] for c in solver.get_spoken_answer.call_args_list] == ["new one"]


def test_the_bridge_answers_after_a_failed_sync(homeserver, ask, monkeypatch):
    waits = queue.Queue()
    monkeypatch.setattr(matrixapi, "time", SimpleNamespace(
        sleep=waits.put, monotonic=time.monotonic))
    homeserver.failures.put((200, b"<html>not JSON</html>"))
    assert waits.get(timeout=20) == 5
    assert ask("what time is it") == ["what time is it"]


def test_the_retries_have_a_limit(homeserver):
    with patch("hm_matrix_bridge.HiveMessageBusClient") as client:
        bridge = HiveMindMatrixBridge(homeserver.url, TOKEN, ALIAS)
    bridge.bot.client.should_listen = False
    client.return_value.connect.assert_called_once_with(
        site_id="matrix", handshake_max_retries=10)


def test_a_refused_token_ends_the_listener(homeserver, ask):
    homeserver.failures.put((401, b'{"errcode": "M_UNKNOWN_TOKEN"}'))
    thread = ask.bridge.bot.client.sync_thread
    thread.join(20)
    assert not thread.is_alive()


def test_the_command_ends_when_the_listener_ends():
    with patch("hm_matrix_bridge.__main__.HiveMindMatrixBridge") as bridge, \
            pytest.raises(SystemExit) as end:
        main(["run", "--matrixtoken", TOKEN], standalone_mode=False)
    bridge.return_value.bot.client.sync_thread.join.assert_called_once_with()
    assert end.value.code == "the Matrix listener stopped"


CONNECTION = {"key": "k", "password": "p", "host": "ws://server.example", "port": 5679,
              "lang": "pt-pt"}


@pytest.mark.parametrize("args, env", [
    (["--key", "k", "--password", "p", "--host", "server.example", "--port", "5679",
      "--lang", "pt-pt", "--matrixtoken", TOKEN], {}),
    ([], {"HIVEMIND_ACCESS_KEY": "k", "HIVEMIND_PASSWORD": "p",
          "HIVEMIND_HOST": "ws://server.example", "HIVEMIND_PORT": "5679",
          "HIVEMIND_LANG": "pt-pt", "MATRIX_TOKEN": TOKEN}),
])
def test_the_options_and_the_environment_reach_the_bridge(monkeypatch, args, env):
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    with patch("hm_matrix_bridge.__main__.HiveMindMatrixBridge") as bridge, \
            pytest.raises(SystemExit):
        main(["run", *args], standalone_mode=False)
    given = bridge.call_args.kwargs
    assert {name: given[name] for name in CONNECTION} == CONNECTION
    assert (given["matrix_token"], given["self_signed"]) == (TOKEN, False)
