import io
import unittest
from reader import read_message, InvalidMessageError


class TestFrameParsing(unittest.TestCase):

    def test_valid_frame(self):
        data = b"\x00\x03END"
        stream = io.BytesIO(data)

        header, payload = read_message(stream)

        self.assertEqual(payload, b"END")

    def test_payload_too_long(self):
        data = b"\x10\x01REFUND|98765|42.00|EUR\x00\x03END"
        stream = io.BytesIO(data)

        with self.assertRaises(InvalidMessageError):
            read_message(stream)

    def test_zero_length_payload(self):
        data = b"\x00\x00"
        stream = io.BytesIO(data)

        with self.assertRaises(InvalidMessageError):
            read_message(stream)

    def test_truncated_payload(self):
        data = b"\x00\x08REFUND"
        stream = io.BytesIO(data)

        with self.assertRaises(InvalidMessageError):
            read_message(stream)
    
    def test_truncated_header(self):
        data = b"\x00"
        stream = io.BytesIO(data)

        with self.assertRaises(InvalidMessageError):
            read_message(stream)

if __name__ == "__main__":
    unittest.main()