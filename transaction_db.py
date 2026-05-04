import sqlite3
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Transaction:
    transaction_type: str
    transaction_id: str
    amount: Decimal
    currency: str

    @classmethod
    def from_list(cls, data: list):
        return cls(
            transaction_type=data[0],
            transaction_id=data[1],
            amount=Decimal(data[2]),
            currency=data[3]
        )


class TransactionDB:
    def __init__(self, db_path: str = "transactions.db"):
        try:
            self.conn = sqlite3.connect(db_path)
        except sqlite3.Error as e:
            raise RuntimeError(f"Cannot connect to DB: {e}")

        self._create_table()

    def _create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_type TEXT NOT NULL,
                transaction_id TEXT NOT NULL,
                amount TEXT NOT NULL,
                currency TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def insert(self, tx: Transaction):
        self.conn.execute(
            """
            INSERT INTO transactions (
                transaction_type,
                transaction_id,
                amount,
                currency
            ) VALUES (?, ?, ?, ?)
            """
            , (
            tx.transaction_type,
            tx.transaction_id,
            str(tx.amount),
            tx.currency,
        ))
        self.conn.commit()

    def close(self):
        self.conn.close()