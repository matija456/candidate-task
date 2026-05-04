# Candidate programming task 01

## Description
This project implements a TCP client/server system that processes length-prefixed binary messages and converts character encoding from ISO-8859-2 to UTF-8. The server writes decoded messages to a text file and stores parsed transaction data in an SQLite database.

## Requirements

- Python 3.10+ (tested on 3.14.4)
- Standard library only (no external dependencies)

## Run Server

You can start the server using default configuration:

```bash
python server.py
```
By default, the server uses:

- host: 0.0.0.0
- port: 9000
- database file: transactions.db
- output file: transactions.txt

You can override these settings using command-line arguments:

```bash
python server.py --host 127.0.0.1 --port 5000 --db transactions.db --output output.txt
```

## Run Client

You can run the client by providing an input file:

```bash
python client.py --input input/sample-input-ascii.bin
```

By default, the client uses:

- host: 127.0.0.1
- port: 9000

You can override these settings using command-line arguments:

```bash
python client.py --input input/sample-input-ascii.bin --host 127.0.0.1 --port 5000
```

## Check Database

To inspect stored data in the SQLite database:

```bash
python check_db.py
```

To inspect a custom database file (must match the one used by the server):

```bash
python check_db.py --db messages.db
```

Example output:

```text
(1, 'PAYMENT', '12345', '100.50', 'HRK')
(2, 'REFUND', '98765', '42.00', 'EUR')
(3, 'UPLATA', 'ČĆŽŠĐ', '100.50', 'HRK')
(4, 'STORNO', 'žćčšđ', '42.00', 'EUR')
```

## Protocol

Each message is encoded as:

- 2-byte unsigned integer (big-endian) representing payload length
- Followed by the payload bytes

Rules:
- Payload length must be between 1 and 4096 bytes
- Zero-length payload is invalid
- Truncated header or payload is considered an error

## Testing

Run tests with:

```bash
python -m unittest discover -s tests -v
```

The test suite includes:
- Unit tests for frame parsing and protocol validation, including edge cases (invalid lengths, truncated data)
- Integration test covering end-to-end client-to-server flow (TCP → file → database)

## Project Structure

- `client.py` – reads framed messages from input file and sends them to the server
- `server.py` – receives messages, decodes payload, writes to file and database
- `reader.py` – reads and validates length-prefixed messages
- `parser.py` – parses decoded messages into transaction objects
- `transaction_db.py` – handles SQLite database operations
- `check_db.py` – helper script to inspect stored data
- `transactions.sql` – SQL schema definition for the transactions table

- `input/` – sample input files (valid and invalid test cases)
- `tests/` – unit and integration tests

## Input Files

The `input` directory contains:
- Provided sample input files (valid messages)
- Additional test files with intentionally malformed data to verify error handling

These files are used to demonstrate correct processing as well as proper handling of invalid or corrupted frames.

## Notes

- The SQLite database file (`transactions.db`) is created automatically on server startup if it does not exist.
- The output text file (`transactions.txt`) is created automatically when the first message is written, if it does not exist.
- Both files can be safely deleted while the server is not running.

## Design Note

### Assumptions
- Input data follows the defined framing protocol (2-byte length prefix + payload)
- Payload format is `type|id|amount|currency`
- Invalid messages may appear and should not crash the server
- Multiple clients can connect sequentially, but concurrent client processing is not supported

### Trade-offs
- TCP is treated as a byte stream, so message boundaries are handled manually using length-prefixed framing
- The server is single-threaded for simplicity and clarity, sacrificing scalability
- SQLite is used for simplicity and zero external dependencies instead of a full database system
- File writes are flushed immediately to ensure test reliability, at the cost of performance

### Design Decisions
- Payloads are decoded from ISO-8859-2 to UTF-8 for compatibility
- Frame validation is strict to prevent malformed data from propagating