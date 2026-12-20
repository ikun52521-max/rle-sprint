# Run-length encoder tuned purely for speed.
# Reads the single file in /input (<id>.in, one line of lowercase letters)
# and writes its run-length encoding to /output/<id>.out, e.g. aaabbc -> a3b2c1.
from os import listdir

# Precomputed pieces "a1".."a63", ..., "z1".."z63": a table lookup per run
# is faster than formatting the letter and count each time.  Runs of 64 or
# more are rare and take the formatting fallback in encode().
NUMBERS = [str(n).encode() for n in range(64)]
PIECES = [[bytes([c]) + num for num in NUMBERS] for c in range(97, 123)]


def encode(data):
    n = len(data)
    if n >= 2000:
        # XOR the line, read as one big integer, with itself shifted by one
        # byte: byte i of the result is data[i] ^ data[i-1], which is zero
        # exactly where a letter repeats its predecessor.  No zero byte at
        # all means every run has length 1, and the answer is the letters
        # interleaved with "1"s, built by two C-speed slice assignments.
        x = int.from_bytes(data, "big")
        if 0 not in (x ^ (x >> 8)).to_bytes(n, "big"):
            out = bytearray(2 * n)
            out[0::2] = data
            out[1::2] = b"1" * n
            return bytes(out)
        # One run for the whole line: check a first block cheaply, then the
        # whole line, both as C-speed comparisons.
        if data[:4096] == data[:1] * 4096 and data == data[:1] * n:
            return data[:1] + str(n).encode()
    # General case: one pass over the bytes, counting each run and
    # appending its precomputed piece.
    parts = []
    append = parts.append
    prev = data[0]
    count = 1
    for ch in data[1:]:
        if ch == prev:
            count += 1
        else:
            append(PIECES[prev - 97][count] if count < 64
                   else bytes([prev]) + str(count).encode())
            prev = ch
            count = 1
    append(PIECES[prev - 97][count] if count < 64
           else bytes([prev]) + str(count).encode())
    return b"".join(parts)


# Driver: locate the lone input file, drop its line ending (CRLF, LF, or
# none at all), then emit the encoded form plus a trailing newline.
_entry = listdir("/input")[0]
with open("/input/" + _entry, "rb") as _src:
    _payload = _src.read()
if _payload.endswith(b"\r\n"):
    _payload = _payload[:-2]
elif _payload.endswith(b"\n"):
    _payload = _payload[:-1]
_target = "/output/" + _entry[:-3] + ".out"
with open(_target, "wb") as _dst:
    _dst.write(encode(_payload) + b"\n")
