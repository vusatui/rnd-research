"""Lab 2 - leave an object store: probe what "S3-compatible" really covers, then move a bucket and prove nothing got lost.

    python ex2_s3_exit/s3_exit.py [--objects 300] [--keep-running]

Part A  compatibility probe: 14 S3 features against the source (moto, an AWS S3 emulator) and two open-source targets (SeaweedFS, Garage).
        Each probe checks behaviour, not just "the call returned 200" (e.g. object lock must actually refuse a delete).
Part B  migration drill: a versioned, tagged bucket with metadata on the source -> copy latest versions to each target with
        metadata, content type and tags -> re-read and compare SHA-256 of every object -> list what was left behind.
Part C  cut-over: the sample app's storage.py writes to the target by changing only environment variables.

Everything runs on localhost; timings show the mechanics, not provider performance. moto is an emulator: real AWS S3 can differ."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
import random
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.paths import RESULTS, SAMPLE, WORKSHOP  # noqa: E402
from ex2_s3_exit.stores import client, start_all, stop_all  # noqa: E402

MiB = 1024 * 1024


def _err(e: Exception) -> str:
    r = getattr(e, "response", None)
    if r:
        return f'{r.get("Error", {}).get("Code", "?")} (HTTP {r.get("ResponseMetadata", {}).get("HTTPStatusCode", "?")})'
    return type(e).__name__ + ": " + str(e)[:80]


# ---------------- Part A: probes. Each returns (status, detail); status in ok | partial | missing ----------------
def p_put_get_metadata(c, b):
    c.put_object(Bucket=b, Key="m.txt", Body=b"hello", ContentType="text/plain", Metadata={"parcel-id": "P-1"})
    h = c.head_object(Bucket=b, Key="m.txt")
    ok = h["Metadata"].get("parcel-id") == "P-1" and h["ContentType"] == "text/plain"
    return ("ok", "metadata + content type round-trip") if ok else ("partial", f"got {h['Metadata']} {h['ContentType']}")


def p_multipart(c, b):
    u = c.create_multipart_upload(Bucket=b, Key="big.bin")
    parts = []
    for i in (1, 2):
        r = c.upload_part(Bucket=b, Key="big.bin", PartNumber=i, UploadId=u["UploadId"], Body=bytes([i]) * (5 * MiB))
        parts.append({"PartNumber": i, "ETag": r["ETag"]})
    c.complete_multipart_upload(Bucket=b, Key="big.bin", UploadId=u["UploadId"], MultipartUpload={"Parts": parts})
    n = c.head_object(Bucket=b, Key="big.bin")["ContentLength"]
    return ("ok", "2 x 5 MiB parts") if n == 10 * MiB else ("partial", f"size {n}")


def p_list_pagination(c, b):
    for i in range(7):
        c.put_object(Bucket=b, Key=f"page/{i}", Body=b"x")
    keys, tok = [], None
    while True:
        kw = {"Bucket": b, "Prefix": "page/", "MaxKeys": 3} | ({"ContinuationToken": tok} if tok else {})
        r = c.list_objects_v2(**kw)
        keys += [o["Key"] for o in r.get("Contents", [])]
        if not r.get("IsTruncated"):
            break
        tok = r["NextContinuationToken"]
    return ("ok", "ListObjectsV2, 3 pages") if len(keys) == 7 else ("partial", f"{len(keys)} of 7 keys")


def p_presigned_get(c, b):
    c.put_object(Bucket=b, Key="p.txt", Body=b"presigned")
    url = c.generate_presigned_url("get_object", Params={"Bucket": b, "Key": "p.txt"}, ExpiresIn=60)
    body = urllib.request.urlopen(url, timeout=10).read()
    return ("ok", "SigV4 query auth") if body == b"presigned" else ("partial", body[:20])


def p_server_side_copy(c, b):
    c.put_object(Bucket=b, Key="src.txt", Body=b"copy me", Metadata={"k": "v"})
    c.copy_object(Bucket=b, Key="dst.txt", CopySource={"Bucket": b, "Key": "src.txt"})
    h = c.head_object(Bucket=b, Key="dst.txt")
    return ("ok", "CopyObject keeps metadata") if h["Metadata"].get("k") == "v" else ("partial", "copied, metadata lost")


def p_tagging(c, b):
    c.put_object(Bucket=b, Key="t.txt", Body=b"t")
    c.put_object_tagging(Bucket=b, Key="t.txt", Tagging={"TagSet": [{"Key": "retention", "Value": "7y"}]})
    t = c.get_object_tagging(Bucket=b, Key="t.txt")["TagSet"]
    return ("ok", "object tags") if t == [{"Key": "retention", "Value": "7y"}] else ("partial", str(t))


def p_versioning(c, b):
    c.put_bucket_versioning(Bucket=b, VersioningConfiguration={"Status": "Enabled"})
    c.put_object(Bucket=b, Key="v.txt", Body=b"1")
    c.put_object(Bucket=b, Key="v.txt", Body=b"2")
    vs = c.list_object_versions(Bucket=b, Prefix="v.txt").get("Versions", [])
    return ("ok", "2 versions kept") if len(vs) == 2 else ("partial", f"config accepted, {len(vs)} version(s) kept")


def p_object_lock(c, b):
    lb = b + "-lock"
    c.create_bucket(Bucket=lb, ObjectLockEnabledForBucket=True)
    until = datetime.now(timezone.utc) + timedelta(days=1)
    r = c.put_object(Bucket=lb, Key="w.txt", Body=b"worm", ObjectLockMode="COMPLIANCE", ObjectLockRetainUntilDate=until,
                     ChecksumAlgorithm="SHA256")  # AWS requires an integrity checksum on object-lock writes
    vid = r.get("VersionId")
    if not vid:
        return "partial", "accepted, but no version id -> nothing to protect"
    try:
        c.delete_object(Bucket=lb, Key="w.txt", VersionId=vid)
        return "partial", "retention accepted but the locked version could be deleted"
    except Exception as e:  # noqa: BLE001
        return "ok", f"delete refused: {_err(e)}"


def p_lifecycle(c, b):
    c.put_bucket_lifecycle_configuration(Bucket=b, LifecycleConfiguration={"Rules": [
        {"ID": "expire-tmp", "Status": "Enabled", "Filter": {"Prefix": "tmp/"}, "Expiration": {"Days": 30}}]})
    r = c.get_bucket_lifecycle_configuration(Bucket=b)["Rules"]
    return ("ok", "expiration rule round-trip (archive tiers not tested)") if r and r[0].get("ID") == "expire-tmp" else ("partial", str(r))


def p_bucket_policy(c, b):
    pol = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject",
                                                  "Resource": f"arn:aws:s3:::{b}/public/*"}]}
    c.put_bucket_policy(Bucket=b, Policy=json.dumps(pol))
    got = json.loads(c.get_bucket_policy(Bucket=b)["Policy"])
    return ("ok", "policy stored (enforcement not tested)") if got.get("Statement") else ("partial", "empty policy")


def p_cors(c, b):
    c.put_bucket_cors(Bucket=b, CORSConfiguration={"CORSRules": [{"AllowedMethods": ["GET"], "AllowedOrigins": ["https://parcelhub.example"]}]})
    r = c.get_bucket_cors(Bucket=b)["CORSRules"]
    return ("ok", "CORS rule round-trip") if r else ("partial", "empty")


def p_conditional_write(c, b):
    c.put_object(Bucket=b, Key="once.txt", Body=b"1", IfNoneMatch="*")
    try:
        c.put_object(Bucket=b, Key="once.txt", Body=b"2", IfNoneMatch="*")
        return "partial", "If-None-Match ignored: second write overwrote the object"
    except Exception as e:  # noqa: BLE001
        return "ok", f"second write refused: {_err(e)}"


def p_checksum_sha256(c, b):
    c.put_object(Bucket=b, Key="ck.txt", Body=b"checksum", ChecksumAlgorithm="SHA256")
    h = c.head_object(Bucket=b, Key="ck.txt", ChecksumMode="ENABLED")
    return ("ok", "x-amz-checksum-sha256 stored and returned") if h.get("ChecksumSHA256") else ("partial", "write accepted, checksum not returned")


def p_sse_s3(c, b):
    c.put_object(Bucket=b, Key="enc.txt", Body=b"secret", ServerSideEncryption="AES256")
    h = c.head_object(Bucket=b, Key="enc.txt")
    return ("ok", "SSE-S3 reported") if h.get("ServerSideEncryption") == "AES256" else ("partial", "accepted, not reported back")


PROBES = [("put/get + user metadata", p_put_get_metadata), ("multipart upload", p_multipart), ("list v2 pagination", p_list_pagination),
          ("presigned GET", p_presigned_get), ("server-side copy", p_server_side_copy), ("object tagging", p_tagging),
          ("bucket versioning", p_versioning), ("object lock (WORM)", p_object_lock), ("lifecycle rules", p_lifecycle),
          ("bucket policy", p_bucket_policy), ("CORS", p_cors), ("conditional write (If-None-Match)", p_conditional_write),
          ("SHA-256 checksum", p_checksum_sha256), ("SSE-S3 encryption flag", p_sse_s3)]


def probe(store) -> dict:
    c = client(store)
    out = {}
    for i, (name, fn) in enumerate(PROBES):
        b = f"probe-{i:02d}"
        try:
            c.create_bucket(Bucket=b)
            out[name] = fn(c, b)
        except Exception as e:  # noqa: BLE001
            out[name] = ("missing", _err(e))
    return out


# ---------------- Part B: migration drill ----------------
def seed_source(c, bucket: str, n: int, seed=7) -> dict:
    rnd = random.Random(seed)
    c.create_bucket(Bucket=bucket)
    c.put_bucket_versioning(Bucket=bucket, VersioningConfiguration={"Status": "Enabled"})
    total = 0

    def put(i):
        size = rnd_sizes[i]
        body = hashlib.sha256(str(i).encode()).digest() * (size // 32 + 1)
        body = body[:size]
        c.put_object(Bucket=bucket, Key=f"photos/P-{i:05d}.jpg", Body=body, ContentType="image/jpeg",
                     Metadata={"parcel-id": f"P-{i:05d}", "captured-by": "driver-app"},
                     Tagging="retention=7y&class=evidence")
        return size
    rnd_sizes = [rnd.choice([16, 64, 128, 256, 512, 1024]) * 1024 for _ in range(n)]
    with ThreadPoolExecutor(8) as ex:
        total = sum(ex.map(put, range(n)))
    overwritten = list(range(0, n, 10))  # every 10th photo re-uploaded once -> an old version exists
    for i in overwritten:
        c.put_object(Bucket=bucket, Key=f"photos/P-{i:05d}.jpg", Body=b"re-shot" + bytes(1000), ContentType="image/jpeg",
                     Metadata={"parcel-id": f"P-{i:05d}", "captured-by": "driver-app"}, Tagging="retention=7y&class=evidence")
    return {"objects": n, "bytes": total, "old_versions": len(overwritten)}


def list_all(c, bucket):
    keys, tok = [], None
    while True:
        r = c.list_objects_v2(Bucket=bucket, **({"ContinuationToken": tok} if tok else {}))
        keys += [(o["Key"], o["Size"]) for o in r.get("Contents", [])]
        if not r.get("IsTruncated"):
            return keys
        tok = r["NextContinuationToken"]


def migrate(src, dst, bucket: str, threads=8) -> dict:
    cs, cd = client(src), client(dst)
    cd.create_bucket(Bucket=bucket)
    keys = list_all(cs, bucket)
    stats = {"objects": len(keys), "bytes": 0, "tags_copied": 0, "tag_errors": 0, "errors": []}

    def one(k):
        o = cs.get_object(Bucket=bucket, Key=k)
        body = o["Body"].read()
        cd.put_object(Bucket=bucket, Key=k, Body=body, ContentType=o.get("ContentType", "binary/octet-stream"), Metadata=o.get("Metadata", {}))
        tags = cs.get_object_tagging(Bucket=bucket, Key=k)["TagSet"]
        tag_ok = None
        if tags:
            try:
                cd.put_object_tagging(Bucket=bucket, Key=k, Tagging={"TagSet": tags})
                tag_ok = True
            except Exception:  # noqa: BLE001
                tag_ok = False
        return len(body), hashlib.sha256(body).hexdigest(), tag_ok

    t0 = time.perf_counter()
    digests = {}
    with ThreadPoolExecutor(threads) as ex:
        for (k, _), r in zip(keys, ex.map(lambda kv: one(kv[0]), keys)):
            n, d, tag_ok = r
            digests[k] = d
            stats["bytes"] += n
            stats["tags_copied"] += tag_ok is True
            stats["tag_errors"] += tag_ok is False
    stats["copy_seconds"] = round(time.perf_counter() - t0, 2)

    # verify: re-read every object from the target, compare SHA-256, metadata, content type
    t1 = time.perf_counter()

    def check(k):
        o = cd.get_object(Bucket=bucket, Key=k)
        body = o["Body"].read()
        bad = []
        if hashlib.sha256(body).hexdigest() != digests[k]:
            bad.append("sha256")
        if o.get("Metadata", {}).get("parcel-id") is None:
            bad.append("metadata")
        if o.get("ContentType") != "image/jpeg":
            bad.append("content-type")
        return bad
    with ThreadPoolExecutor(threads) as ex:
        res = list(ex.map(lambda kv: check(kv[0]), keys))
    stats["verify_seconds"] = round(time.perf_counter() - t1, 2)
    stats["mismatch"] = {f: sum(f in r for r in res) for f in ("sha256", "metadata", "content-type")}
    stats["verified_ok"] = sum(not r for r in res)
    stats["MBps_copy_localhost"] = round(stats["bytes"] / MiB / max(stats["copy_seconds"], 1e-6), 1)
    try:
        vs = cs.list_object_versions(Bucket=bucket).get("Versions", [])
        stats["left_behind_old_versions"] = sum(1 for v in vs if not v["IsLatest"])
    except Exception as e:  # noqa: BLE001
        stats["left_behind_old_versions"] = _err(e)
    return stats


# ---------------- Part C: cut-over of the sample app ----------------
def cutover(dst, bucket: str) -> dict:
    env = {"S3_ENDPOINT": dst.endpoint, "PHOTO_BUCKET": bucket, "AWS_ACCESS_KEY_ID": dst.key, "AWS_SECRET_ACCESS_KEY": dst.secret,
           "AWS_DEFAULT_REGION": dst.region}
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)
    sys.path.insert(0, str(SAMPLE / "app"))
    try:
        import boto3
        boto3.DEFAULT_SESSION = None  # boto3 caches credentials in its default session: a real cut-over = restart the process
        storage = importlib.reload(importlib.import_module("storage"))
        key = storage.save_photo("P-CUTOVER", b"\xff\xd8 new photo after cut-over")
        got = client(dst).get_object(Bucket=bucket, Key=key)["Body"].read()
        return {"code_changes": 0, "env_vars_changed": sorted(env), "written_key": key, "read_back_ok": got.startswith(b"\xff\xd8")}
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        sys.path.remove(str(SAMPLE / "app"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--objects", type=int, default=300)
    ap.add_argument("--keep-running", action="store_true", help="leave the three servers running (Ctrl-C to stop)")
    a = ap.parse_args(argv)
    print("Starting local S3 endpoints (moto, SeaweedFS, Garage)...")
    stores = start_all()
    try:
        print("  " + "  ".join(f"{s.name} -> {s.endpoint}" for s in stores))
        print("\nA. Compatibility probe (behaviour, not just HTTP 200)")
        matrix = {s.name: probe(s) for s in stores}
        names = [s.name for s in stores]
        print(f"  {'feature':36}" + "".join(f"{n.split(' ')[0]:>12}" for n in names))
        for f, _ in PROBES:
            print(f"  {f:36}" + "".join(f"{matrix[n][f][0]:>12}" for n in names))
        for n in names:
            notes = [f"{f}: {matrix[n][f][1]}" for f, _ in PROBES if matrix[n][f][0] != "ok"]
            if notes:
                print(f"  -- {n}: " + " | ".join(notes))
        score = {n: sum(v[0] == "ok" for v in matrix[n].values()) for n in names}
        print("  fully working: " + ", ".join(f"{n.split(' ')[0]} {score[n]}/{len(PROBES)}" for n in names))

        print(f"\nB. Migration drill: {a.objects} photos, versioned + tagged, from {stores[0].name}")
        seed = seed_source(client(stores[0]), "parcelhub-photos", a.objects)
        print(f"  source: {seed['objects']} objects ({seed['bytes'] / MiB:.1f} MiB first upload), {seed['old_versions']} of them re-uploaded -> older versions exist")
        drills = {}
        for t in stores[1:]:
            st = migrate(stores[0], t, "parcelhub-photos")
            drills[t.name] = st
            print(f"  -> {t.name:10} copied {st['objects']} latest objects ({st['bytes'] / MiB:.1f} MiB) in {st['copy_seconds']} s "
                  f"({st['MBps_copy_localhost']} MiB/s on localhost), verified {st['verified_ok']}/{st['objects']} "
                  f"(mismatch {st['mismatch']}), tags {st['tags_copied']} copied / {st['tag_errors']} failed, "
                  f"old versions left behind: {st['left_behind_old_versions']}")

        print("\nC. Cut-over: sample_infra/app/storage.py against each target, env vars only")
        cut = {}
        for t in stores[1:]:
            cut[t.name] = cutover(t, "parcelhub-photos")
            print(f"  {t.name:10} code changes {cut[t.name]['code_changes']}, env {cut[t.name]['env_vars_changed']}, read back ok: {cut[t.name]['read_back_ok']}")
    finally:
        if not a.keep_running:
            stop_all(stores)
    res = {"date": date.today().isoformat(), "stores": [{"name": s.name, "role": s.role} for s in stores],
           "probe": matrix, "seed": seed, "migration": drills, "cutover": cut}
    out = RESULTS / f"ex2_s3_exit_{date.today().isoformat()}.json"
    out.write_text(json.dumps(res, indent=1))
    print(f"\nwrote {out.relative_to(WORKSHOP)}")
    if a.keep_running:
        print("servers still running; stop with: pkill -f moto_server; pkill -f 'weed server'; pkill -f 'garage -c'")
    return res


if __name__ == "__main__":
    main()
