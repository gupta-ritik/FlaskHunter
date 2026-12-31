import os
import socket
from pathlib import Path


def test_isolated() -> None:
    assert os.getuid() != 0
    assert set(os.listdir("/sys/class/net")) == {"lo"}
    assert not Path("/var/run/docker.sock").exists()
    assert not {"GH_TOKEN", "GITHUB_TOKEN", "FH_CANARY"} & os.environ.keys()
    with socket.socket() as client:
        client.settimeout(1)
        assert client.connect_ex(("192.0.2.1", 443)) != 0
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        with (
            socket.create_connection(server.getsockname(), timeout=1) as peer,
            server.accept()[0] as conn,
        ):
            conn.sendall(b"ok")
            assert peer.recv(2) == b"ok"
