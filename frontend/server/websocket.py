"""The small part of RFC 6455 that the terminal needs: text in, text and bytes out."""
import base64
import hashlib
import struct
import threading

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_MESSAGE = 1_000_000
CONTINUATION, TEXT, BINARY, CLOSE, PING, PONG = 0x0, 0x1, 0x2, 0x8, 0x9, 0xA


class Closed(Exception):
    pass


def accept_key(key):
    return base64.b64encode(hashlib.sha1((key + GUID).encode()).digest()).decode()


class WebSocket:
    def __init__(self, reader, writer):
        self._reader, self._writer = reader, writer
        self._lock = threading.Lock()
        self._closing = False

    def _exactly(self, count):
        data = self._reader.read(count)
        if len(data) < count:
            raise Closed
        return data

    def _frame(self):
        first, second = self._exactly(2)
        final, opcode, length = first & 0x80, first & 0x0F, second & 0x7F
        if first & 0x70 or not second & 0x80:  # Extensions were not agreed; clients must mask
            raise Closed
        if length == 126:
            length = struct.unpack("!H", self._exactly(2))[0]
        elif length == 127:
            length = struct.unpack("!Q", self._exactly(8))[0]
        if length > MAX_MESSAGE or (opcode >= 0x8 and (length > 125 or not final)):
            raise Closed
        mask = self._exactly(4)
        payload = self._exactly(length)
        key = (mask * (length // 4 + 1))[:length]
        plain = (int.from_bytes(payload, "big") ^ int.from_bytes(key, "big")).to_bytes(length, "big")
        return final, opcode, plain

    def receive(self):
        """Return the next text message."""
        parts, started = b"", False
        while True:
            final, opcode, payload = self._frame()
            if opcode == PING:
                self._send(PONG, payload)
            elif opcode == PONG:
                pass
            elif opcode == CLOSE:
                self.close()
                raise Closed
            elif opcode in (TEXT, CONTINUATION) and (opcode == CONTINUATION) == started:
                parts, started = parts + payload, True
                if len(parts) > MAX_MESSAGE:
                    raise Closed
                if final:
                    try:
                        return parts.decode("utf-8")
                    except UnicodeDecodeError:
                        raise Closed from None
            else:
                raise Closed

    def _send(self, opcode, payload):
        size = len(payload)
        if size < 126:
            head = struct.pack("!BB", 0x80 | opcode, size)
        elif size < 65536:
            head = struct.pack("!BBH", 0x80 | opcode, 126, size)
        else:
            head = struct.pack("!BBQ", 0x80 | opcode, 127, size)
        with self._lock:
            if self._closing:  # Nothing may follow a close frame, not even a second one
                raise Closed
            self._closing = opcode == CLOSE
            try:
                self._writer.write(head + payload)
                self._writer.flush()
            except (OSError, ValueError):
                raise Closed from None

    def send_text(self, text):
        self._send(TEXT, text.encode("utf-8"))

    def send_bytes(self, data):
        self._send(BINARY, data)

    def close(self):
        try:
            self._send(CLOSE, struct.pack("!H", 1000))
        except Closed:
            pass
