"""Minimal protobuf wire format read/write. No schema files needed."""


def _varint(n: int) -> bytes:
    if n < 0:
        n += 1 << 64
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def _read_varint(buf: bytes, i: int):
    shift = val = 0
    while i < len(buf):
        b = buf[i]
        i += 1
        val |= (b & 0x7F) << shift
        if not b & 0x80:
            return val, i
        shift += 7
    return val, i


def f_int(no: int, val: int) -> bytes:
    return _varint(no << 3) + _varint(int(val))


def f_bytes(no: int, val: bytes) -> bytes:
    return _varint(no << 3 | 2) + _varint(len(val)) + val


def f_str(no: int, val: str) -> bytes:
    return f_bytes(no, val.encode())


def f_msg(no: int, parts) -> bytes:
    return f_bytes(no, b"".join(parts))


def decode(buf: bytes) -> dict:
    """Decode into {field_no: [values]}. Nested messages stay raw bytes."""
    out: dict = {}
    i, n = 0, len(buf)
    while i < n:
        try:
            key, i = _read_varint(buf, i)
        except Exception:
            break
        no, wt = key >> 3, key & 7
        if wt == 0:
            v, i = _read_varint(buf, i)
            out.setdefault(no, []).append(v)
        elif wt == 2:
            ln, i = _read_varint(buf, i)
            out.setdefault(no, []).append(buf[i:i + ln])
            i += ln
        elif wt == 5:
            i += 4
        elif wt == 1:
            i += 8
        else:
            break
    return out
