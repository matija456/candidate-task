import argparse
import socket
from transaction_db import TransactionDB
from reader import InvalidMessageError, read_message
from parser import parse_for_db

def main() -> None:
    

    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", default=9000, type=int)
    parser.add_argument("--db", default="transactions.db")
    parser.add_argument("--output", default="transactions.txt")
    args = parser.parse_args()

    try:
        db = TransactionDB(args.db)
    except Exception as e:
        print(f"Database error: {e}")
        raise SystemExit(1)
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind((args.host, args.port))
            s.listen(5)
            print(f"Server listening on {args.host}:{args.port}")
            while True:
                client, addr = s.accept()
                with client, client.makefile("rb") as f:
                    try:
                        with open(args.output, "a", encoding="utf-8") as file:
                            while True:
                                message = read_message(f)
                                if message is None:
                                    break
                                header, payload = message
                                decoded = payload.decode("iso-8859-2")
                                file.write(decoded + "\n")
                                file.flush()

                                transaction = parse_for_db(decoded)
                                if transaction is not None:
                                    db.insert(transaction)
                    except InvalidMessageError as e:
                        print(f"Frame error from {addr}: {e}")
                    except Exception as e:
                        print(f"Error from {addr}: {e}")
    finally:
        db.close()
                    


if __name__ == "__main__":
    main()