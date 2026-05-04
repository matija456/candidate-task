MAX_PAYLOAD_SIZE = 4096


class InvalidMessageError(Exception):
    pass


def read_message(stream):
    header = stream.read(2)

    if header == b"":
        return None
    if len(header) != 2:
        raise InvalidMessageError(f"Truncated header: got {len(header)} byte instead od expected 2")
    
    payload_len = int.from_bytes(header, "big")

    if payload_len == 0:
        raise InvalidMessageError("Zero-length payload is invalid.")
    
    if payload_len > MAX_PAYLOAD_SIZE:
        raise InvalidMessageError(f"Invalid payload: {payload_len}. Valid payload size: 1 to 4096 bytes.")
    
    payload = read_payload(stream, payload_len)

    return header, payload

def read_payload(stream, size):
    data = b""

    while(len(data) < size):
        part = stream.read(size - len(data))
        if part == b"":
            break
        data += part

    if len(data) < size:
        raise InvalidMessageError(f"Truncated payload: got {len(data)} instead of {size}")
    return data