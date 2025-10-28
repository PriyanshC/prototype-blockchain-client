from typing import List, Dict

from hashlib import sha256

def merkle_hash(a, b):
    concat = f'{a}{b}' if a < b else f'{b}{a}'
    sha = sha256(concat.encode())
    return f'0x{sha.hexdigest()}'

def transaction_hash(tx: dict[str, any], include_signature: bool = True):
    keys = sorted(tx.keys())
    values = []
    for key in keys:
        value = tx[key]
        if key in ['amount', 'lock_time', 'transaction_fee']:
            value = str(value)
        if key == 'signature':
            if not include_signature:
                continue
        values.append(value)
    full_string = ','.join(values)
    sha = sha256(full_string.encode())
    return f'0x{sha.hexdigest()}'

def construct_merkle_tree(txs: List[Dict[str, any]], H=merkle_hash):
    hashes = [transaction_hash(tx) for tx in txs]

    prev_layer: List[str] = hashes
    cur_layer: List[str] = []
    while len(prev_layer) > 1:
        for i in range(0, len(prev_layer) - 1, 2):
            left = prev_layer[i]
            right = prev_layer[i + 1]
            cur_layer.append(H(left, right))
        if len(prev_layer) % 2 == 1:
            cur_layer.append(prev_layer[-1])
        prev_layer = cur_layer
        cur_layer = []

    return prev_layer[0]

def verify_merkle_tree(tx1_hash: str, tx2_hash: str, nodes_hash: List[str], root_hash: str):
    current_hash = merkle_hash(tx1_hash, tx2_hash)

    for node_hash in nodes_hash:
        current_hash = merkle_hash(current_hash, node_hash)

    return current_hash == root_hash
