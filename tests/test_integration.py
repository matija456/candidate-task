import os
import socket
import sqlite3
import subprocess
import sys
import time
import tempfile
import unittest



class TestIntegration(unittest.TestCase):

    @staticmethod
    def check_server(port):
        end = time.time() + 5

        while time.time() < end:
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                    return True
            except OSError:
                time.sleep(0.1)

        return False
        

    def test_client_to_server_flow(self):
        with tempfile.TemporaryDirectory() as tmpdir:


            input_path = os.path.join(tmpdir, "test.bin")
            output_path = os.path.join(tmpdir, "test_results")
            db_path = os.path.join(tmpdir, "transactions.db")
            port = 19000

            with open(input_path, "wb") as f:
                f.write(
                    b"\x00\x18"
                    b"PAYMENT|12345|100.50|HRK"
                    b"\x00\x03"
                    b"END"
                )

            server = subprocess.Popen(
                [
                    sys.executable,
                    "server.py",
                    "--host", "127.0.0.1",
                    "--port", str(port),
                    "--db", db_path,
                    "--output", output_path,
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )

            

            try:
                self.assertTrue(self.check_server(port))

                client = subprocess.run(
                    [
                        sys.executable,
                        "client.py",
                        "--input", input_path,
                        "--host", "127.0.0.1",
                        "--port", str(port)
                    ],
                    capture_output=True
                )

                self.assertEqual(client.returncode, 0)

                waiting_period = time.time() + 5

                output = ""

                while time.time() < waiting_period:
                    if os.path.exists(output_path):
                        with open(output_path, "r", encoding="utf-8") as f:
                            output = f.read()
                            if "END" in output:
                                break
                    time.sleep(0.1)
                self.assertEqual(output.splitlines(), ["PAYMENT|12345|100.50|HRK", "END"])

                conn = sqlite3.connect(db_path)

                rows = conn.execute(
                    """
                    select * from transactions
                    """
                ).fetchall()

                conn.close()
                
                self.assertEqual(rows, [(1, 'PAYMENT', '12345', '100.50', 'HRK')])
                
            finally:
                server.terminate()
                try:
                    server.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    server.kill()

                server.communicate()
        