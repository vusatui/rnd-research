"""Start three local S3 endpoints as plain processes (no Docker, no root), stop them afterwards.

  source  "hyperscaler"  moto_server (pip package `moto`): an emulator of the AWS S3 API. NOT AWS itself.
  target  seaweedfs      SeaweedFS `weed server -s3` (Apache-2.0)
  target  garage         Garage (AGPL-3.0, developed by Deuxfleurs, France), single node

Binaries come from ../setup_tools.sh (./.tools/bin) or $PATH. Everything lives under out/s3lab/ and is deleted on stop."""
from __future__ import annotations

import re
import secrets
import shutil
import socket
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.paths import OUT, tool  # noqa: E402

LAB = OUT / "s3lab"


@dataclass
class Store:
    name: str
    role: str
    endpoint: str
    key: str
    secret: str
    region: str = "us-east-1"
    procs: list = field(default_factory=list)


def _free(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


def _wait(port: int, what: str, timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if not _free(port):
            return
        time.sleep(0.3)
    raise SystemExit(f"{what} did not open port {port} within {timeout}s (see {LAB}/*.log)")


def _spawn(cmd: list[str], log: str):
    return subprocess.Popen(cmd, stdout=open(LAB / log, "w"), stderr=subprocess.STDOUT)


def start_moto(port=5011) -> Store:
    exe = tool("moto_server") or str(Path(sys.executable).parent / "moto_server")
    if not Path(exe).exists():
        raise SystemExit("moto_server not found: pip install -r requirements.txt")
    p = _spawn([exe, "-p", str(port)], "moto.log")
    _wait(port, "moto_server")
    return Store("moto (AWS S3 emulator)", "source", f"http://127.0.0.1:{port}", "testing", "testing", procs=[p])


def start_seaweedfs(port=8343) -> Store | None:
    exe = tool("weed")
    if not exe:
        print("  [skip] SeaweedFS: `weed` not found (run ./setup_tools.sh)")
        return None
    d = LAB / "seaweedfs"
    d.mkdir(parents=True, exist_ok=True)
    p = _spawn([exe, "server", "-ip=127.0.0.1", f"-dir={d}", "-s3", f"-s3.port={port}", "-master.port=9343",
                "-volume.port=8091", "-filer.port=8898", "-volume.max=300",
                "-master.volumeSizeLimitMB=64"], "seaweedfs.log")
    _wait(port, "SeaweedFS")
    time.sleep(3)  # filer + volume registration
    return Store("seaweedfs", "target", f"http://127.0.0.1:{port}", "any", "any", procs=[p])


def start_garage(port=3910) -> Store | None:
    exe = tool("garage")
    if not exe:
        print("  [skip] Garage: `garage` not found (run ./setup_tools.sh)")
        return None
    d = LAB / "garage"
    d.mkdir(parents=True, exist_ok=True)
    conf = d / "garage.toml"
    conf.write_text(f'''metadata_dir = "{d}/meta"
data_dir = "{d}/data"
db_engine = "sqlite"
replication_factor = 1
rpc_bind_addr = "127.0.0.1:3911"
rpc_public_addr = "127.0.0.1:3911"
rpc_secret = "{secrets.token_hex(32)}"
[s3_api]
s3_region = "garage"
api_bind_addr = "127.0.0.1:{port}"
root_domain = ".s3.garage.localhost"
[admin]
api_bind_addr = "127.0.0.1:3913"
admin_token = "{secrets.token_hex(16)}"
''')
    g = [exe, "-c", str(conf)]
    p = _spawn(g + ["server"], "garage.log")
    _wait(port, "Garage")
    run = lambda *a: subprocess.run(g + list(a), capture_output=True, text=True, check=True).stdout  # noqa: E731
    for _ in range(20):
        try:
            node = run("node", "id", "-q").strip()[:16]
            break
        except subprocess.CalledProcessError:
            time.sleep(0.5)
    run("layout", "assign", "-z", "dc1", "-c", "1G", node)
    run("layout", "apply", "--version", "1")
    out = run("key", "create", "lab-key")
    kid = re.search(r"Key ID:\s+(\S+)", out).group(1)
    sec = re.search(r"Secret key:\s+(\S+)", out).group(1)
    run("key", "allow", "--create-bucket", "lab-key")
    return Store("garage", "target", f"http://127.0.0.1:{port}", kid, sec, region="garage", procs=[p])


def start_all() -> list[Store]:
    if LAB.exists():
        shutil.rmtree(LAB)
    LAB.mkdir(parents=True)
    for port in (5011, 8343, 9343, 8091, 8898, 3910, 3911, 3913):
        if not _free(port):
            raise SystemExit(f"port {port} is busy - stop the old lab processes first (pkill -f moto_server; pkill weed; pkill garage)")
    stores = [start_moto()]
    for f in (start_seaweedfs, start_garage):
        s = f()
        if s:
            stores.append(s)
    return stores


def stop_all(stores: list[Store]):
    for s in stores:
        for p in s.procs:
            p.terminate()
            try:
                p.wait(10)
            except subprocess.TimeoutExpired:
                p.kill()


def client(s: Store):
    import boto3
    from botocore.config import Config
    return boto3.client("s3", endpoint_url=s.endpoint, aws_access_key_id=s.key, aws_secret_access_key=s.secret,
                        region_name=s.region, config=Config(s3={"addressing_style": "path"}, retries={"max_attempts": 1},
                                                            request_checksum_calculation="when_required",
                                                            response_checksum_validation="when_required"))
