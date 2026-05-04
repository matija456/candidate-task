from transaction_db import Transaction

def parse_for_db(message: str) -> Transaction | None:
    parts = message.split("|")
    
    if len(parts) == 1:
        return None
    elif len(parts) != 4:
        raise ValueError(f"Invalid number of parts in message. Got {len(parts)} instead of 4.")
    else:
        return Transaction.from_list(parts)