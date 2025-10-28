import ecdsa
from hashlib import sha256
from typing import Dict, List
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from cryptography.hazmat.primitives.serialization import load_der_public_key
from cryptography.exceptions import InvalidSignature
from merkle_tree import construct_merkle_tree, transaction_hash
from file_utils import file_read_json, file_write_json

DEFAULT_GENESIS_TIMESTAMP = 1697412600

def hash_header(header: Dict[str, any]):
    keys = sorted(header.keys())
    values = []
    for key in keys:
        value = header[key]
        if key in ['height', 'timestamp', 'nonce', 'transactions_count', 'difficulty']:
            value = str(value)
        elif key in ['previous_block_header_hash', 'transactions_merkle_root', 'miner']:
            value = str(value)
        values.append(value)
    full_string = ','.join(values)
    sha = sha256(full_string.encode())
    return f'0x{sha.hexdigest()}'

def validate_transaction(tx: Dict[str, any]) -> bool:
    parts = tx['signature'].split(',')
    if len(parts) != 2:
        return False
    public_key_der_hex, signed_hash_hex = parts
    public_key_der = bytes.fromhex(public_key_der_hex[2:])
    public_key = load_der_public_key(public_key_der)

    signed_hash = bytes.fromhex(signed_hash_hex[2:])

    tx_hash_hex = transaction_hash(tx, include_signature=False)
    tx_hash = bytes.fromhex(tx_hash_hex[2:])

    try:
        public_key.verify(
                    signature=signed_hash,
                    data=tx_hash,
                    signature_algorithm=ec.ECDSA(hashes.SHA256()) 
                )
    except InvalidSignature as e:
        pass # TODO fix

    temp2 = sha256(public_key_der).digest()
    temp3 = temp2[-20:]
    temp4 = f'0x{temp3.hex()}'

    if temp4 != tx['sender']:
        return False

    return True

def proof_of_work(header_hash: str, difficulty: int):
    return header_hash.startswith(f"0x{'0'*difficulty}")

class Blockchain:
    def __init__(self, path='blockchain.json'):
        self.blocks: List[Dict[str, any]] = file_read_json(path)

    def latest_header(self):
        return self.blocks[-1]['header']
    
    def append_block(self, block: Dict[str, any]):
        previous_block_header = self.latest_header() if len(self.blocks) > 0 else None
        previous_block_header_hash = hash_header(previous_block_header) if previous_block_header else 0

        block_header = block['header']
        txs = block['transactions']
        block_header_hash = hash_header(block_header)

        expected_height = previous_block_header['height'] + 1 if previous_block_header else 0
        if expected_height != block_header['height']:
            return False
        
        expected_difficulty = 1 + block_header['height'] // 50
        if block_header['difficulty'] != expected_difficulty:
            return False

        if previous_block_header_hash != block_header['previous_block_header_hash']:
            return False
        
        if construct_merkle_tree(txs) != block_header['transactions_merkle_root']:
            return False

        if not proof_of_work(block_header_hash, block_header['difficulty']):
            return False

        if not all(txs, validate_transaction):
            return False

        self.blocks.append(block)
        return True
    
    def get_timestamp(self):
        if not self.blocks:
            return DEFAULT_GENESIS_TIMESTAMP
        previous_header = self.latest_header()
        return previous_header['timestamp'] + 10

    def get_transaction_hash(self, height: int, index: int):
        if height < 0 or height >= len(self.blocks):
            return None
        txs = self.blocks[height]['transactions']
        if index < 0 or index >= len(txs):
            return None
        return transaction_hash(txs[index])

    def write_to_file(self, path):
        file_write_json(path, self.blocks)
        

        
def mine(height, previous_block_header_hash, timestamp, transactions_merkle_root, transactions_count, miner, difficulty):
    nonce = 0
    header = {
        'height': height,
        'previous_block_header_hash': previous_block_header_hash,
        'timestamp': timestamp,
        'transactions_merkle_root': transactions_merkle_root,
        'transactions_count': transactions_count,
        'miner': miner,
        'difficulty': difficulty,
    }
    while True:
        header['nonce'] = nonce
        if proof_of_work(hash_header(header), difficulty):
            return header
        nonce += 1
