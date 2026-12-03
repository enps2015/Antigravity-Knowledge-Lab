"""Decodificador de arquivos .dbc (DATASUS DBF + PKWARE DCL) usando gcc local."""

from __future__ import annotations

import ctypes
import struct
import subprocess
import tempfile
from pathlib import Path
from typing import Iterator

C_SRC = Path(__file__).with_name("dbc_explode.c")


def _load_explode_lib(tmpdir: Path) -> ctypes.CDLL:
    so_path = tmpdir / "dbc_explode.so"
    subprocess.run(
        ["gcc", "-O2", "-shared", "-fPIC", str(C_SRC), "-o", str(so_path)],
        check=True,
        capture_output=True,
    )
    lib = ctypes.CDLL(str(so_path))
    lib.dbc_explode.argtypes = [
        ctypes.c_char_p,
        ctypes.c_size_t,
        ctypes.c_char_p,
        ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_size_t),
    ]
    lib.dbc_explode.restype = ctypes.c_int
    return lib


def iter_dbc_records(dbc_path: Path, lib: ctypes.CDLL | None = None) -> tuple[list[tuple[str, str, int]], int, Iterator[dict[str, str]]]:
    """Decodifica um .dbc em memoria e retorna (fields, n_records, iterator_registros)."""
    raw = dbc_path.read_bytes()
    if len(raw) < 32:
        raise ValueError(f"Arquivo DBC muito curto: {dbc_path}")
    n_rec, hdr_len, rec_len = struct.unpack("<IHH", raw[4:12])
    fields: list[tuple[str, str, int]] = []
    pos = 32
    while pos + 32 <= hdr_len and raw[pos] != 0x0D:
        name = raw[pos : pos + 11].split(b"\x00", 1)[0].decode("ascii", errors="replace").strip()
        ftype = chr(raw[pos + 11])
        flen = raw[pos + 16]
        fields.append((name, ftype, flen))
        pos += 32

    expected_body = n_rec * rec_len
    comp_data = raw[hdr_len + 4 :]
    out_cap = expected_body + 65536

    if lib is None:
        with tempfile.TemporaryDirectory() as td:
            loaded = _load_explode_lib(Path(td))
            out_buf = ctypes.create_string_buffer(out_cap)
            out_len = ctypes.c_size_t(0)
            rc = loaded.dbc_explode(comp_data, len(comp_data), out_buf, out_cap, ctypes.byref(out_len))
    else:
        out_buf = ctypes.create_string_buffer(out_cap)
        out_len = ctypes.c_size_t(0)
        rc = lib.dbc_explode(comp_data, len(comp_data), out_buf, out_cap, ctypes.byref(out_len))

    if rc != 0:
        raise RuntimeError(f"Falha dbc_explode rc={rc} em {dbc_path.name}")
    body = out_buf.raw[: out_len.value]
    if len(body) not in (expected_body, expected_body + 1):
        raise RuntimeError(
            f"Tamanho DBF inesperado em {dbc_path.name}: {len(body)} vs esperado {expected_body}(+1)"
        )

    def _gen() -> Iterator[dict[str, str]]:
        offsets = []
        cur = 1  # pula flag de delecao (1 byte)
        for name, _, flen in fields:
            offsets.append((name, cur, cur + flen))
            cur += flen
        for idx in range(n_rec):
            rec_bytes = body[idx * rec_len : (idx + 1) * rec_len]
            if not rec_bytes or rec_bytes[0:1] == b"*":
                continue
            yield {
                name: rec_bytes[a:b].decode("latin-1", errors="replace").strip()
                for name, a, b in offsets
            }

    return fields, n_rec, _gen()
