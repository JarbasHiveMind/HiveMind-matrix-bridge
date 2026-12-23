import sys

import click
from hm_matrix_bridge import HiveMindMatrixBridge
from ovos_utils.log import LOG

LOG.set_level("DEBUG")


@click.group()
def main():
    pass


@main.command(help="connect a matrix chatroom to hivemind", name="run")
@click.option("--botname", help="thehivebot", type=str)
@click.option("--matrixtoken", type=str, envvar="MATRIX_TOKEN",
              help="access token of the bot account. The variable MATRIX_TOKEN "
                   "keeps it out of the process list")
@click.option("--matrixhost", help="https://matrix.org", default="https://matrix.org", type=str)
@click.option("--room", help="#hivemind-bots:matrix.org", type=str, default="#hivemind-bots:matrix.org")
@click.option("--key", type=str, envvar="HIVEMIND_ACCESS_KEY",
              help="HiveMind access key (default: from the identity file)")
@click.option("--password", type=str, envvar="HIVEMIND_PASSWORD",
              help="HiveMind password (default: from the identity file)")
@click.option("--host", type=str, envvar="HIVEMIND_HOST",
              help="HiveMind host, e.g. ws://127.0.0.1 (default: from the identity file)")
@click.option("--port", type=int, envvar="HIVEMIND_PORT",
              help="HiveMind port (default: from the identity file, or 5678)")
@click.option("--self-signed", is_flag=True,
              help="accept a self-signed TLS certificate of the HiveMind server")
@click.option("--lang", type=str, envvar="HIVEMIND_LANG", default="en-us", show_default=True,
              help="language of the messages in the room")
def launch_bot(botname: str, matrixtoken: str, matrixhost: str, room: str,
               key: str, password: str, host: str, port: int, self_signed: bool, lang: str):
    if host and not host.startswith(("ws://", "wss://")):
        host = "ws://" + host
    node = HiveMindMatrixBridge(matrix_host=matrixhost, matrix_token=matrixtoken,
                                room_alias=room, bot_mention=botname,
                                key=key, password=password, host=host, port=port,
                                self_signed=self_signed, lang=lang)
    try:
        node.bot.client.sync_thread.join()
    except KeyboardInterrupt:
        return
    sys.exit("the Matrix listener stopped")


if __name__ == "__main__":
    main()
