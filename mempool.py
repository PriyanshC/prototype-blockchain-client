from typing import Dict, List

from file_utils import file_read_json, file_write_json

class Mempool:
    def __init__(self, path='mempool.json'):
        self.transactions: List[Dict[str, any]] = file_read_json(path)

    def find_executable_transactions(self, timestamp, N=100):
        # 1. Filter by timestamp
        executable_transactions = filter(lambda tx: tx['lock_time'] < timestamp, self.transactions)

        # 2. Select most profitable
        selected_transactions = sorted(executable_transactions, key=lambda tx: tx['transaction_fee'])[:N]

        # Remove from mempool
        [ self.transactions.remove(tx) for tx in selected_transactions ]

        return selected_transactions

    def write_to_file(self, path: str):
        file_write_json(path, self.transactions)
