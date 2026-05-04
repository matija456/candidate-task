import argparse
import socket
from reader import read_message, InvalidMessageError


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=9000, type=int)
    args = parser.parse_args()

     
    try:
        with socket.create_connection((args.host, args.port)) as s:
            with open(args.input, "rb") as file:
                while True:
                    message = read_message(file)           
                    if message is None:
                        break
                    header, payload = message
                    s.sendall(header + payload)
    except InvalidMessageError as e:
        print(f"Client input error: {e}")
        raise SystemExit(1)
    except Exception as e:
        print(f"Client error: {e}")
        raise SystemExit(1)

if __name__ == "__main__":
    main()


