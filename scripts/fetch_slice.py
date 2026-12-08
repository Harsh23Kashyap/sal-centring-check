"""Fetch a contiguous row range of each released DeepMoji npy file with an HTTP byte-range request.

Usage: python3 scripts/fetch_slice.py <out_dir> <row_start> <row_stop>
Rows are saved as plain float32 npy (allow_pickle=False) with a sha256 manifest.
"""
import ast
import hashlib
import json
import os
import struct
import sys
import urllib.request

import numpy as np

BASE = "https://storage.googleapis.com/ai2i/nullspace/deepmoji/"
NAMES = ["neg_neg", "neg_pos", "pos_neg", "pos_pos"]


def get_range(url, start, stop):
    req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{stop - 1}"})
    with urllib.request.urlopen(req, timeout=600) as r:
        data = r.read()
    if len(data) != stop - start:
        raise RuntimeError(f"short read {len(data)} != {stop - start} for {url}")
    return data


def header(url):
    head = get_range(url, 0, 4096)
    if head[:6] != b"\x93NUMPY":
        raise RuntimeError("not an npy file")
    major = head[6]
    if major == 1:
        hlen, off = struct.unpack("<H", head[8:10])[0], 10
    else:
        hlen, off = struct.unpack("<I", head[8:12])[0], 12
    meta = ast.literal_eval(head[off:off + hlen].decode("latin1"))
    if meta["descr"] not in ("<f4", "<f8") or meta["fortran_order"]:
        raise RuntimeError(f"unexpected header {meta}")
    return off + hlen, meta


def main():
    out_dir, start, stop = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(out_dir, exist_ok=True)
    manifest = {"source": BASE, "row_start": start, "row_stop": stop, "files": {}}
    for name in NAMES:
        url = BASE + name + ".npy"
        data_off, meta = header(url)
        n_rows, dim = meta["shape"]
        itemsize = np.dtype(meta["descr"]).itemsize
        stop_n = min(stop, n_rows)
        raw = get_range(url, data_off + start * dim * itemsize, data_off + stop_n * dim * itemsize)
        arr = np.frombuffer(raw, dtype=meta["descr"]).reshape(stop_n - start, dim).astype(np.float32)
        path = os.path.join(out_dir, f"{name}.npy")
        with open(path, "xb") as f:
            np.save(f, arr, allow_pickle=False)
        manifest["files"][name] = {
            "url": url, "source_shape": list(meta["shape"]), "source_dtype": meta["descr"],
            "rows": [start, stop_n], "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "npy_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
        }
        print(name, arr.shape, flush=True)
    with open(os.path.join(out_dir, "MANIFEST.json"), "x") as f:
        json.dump(manifest, f, indent=1)


if __name__ == "__main__":
    main()
