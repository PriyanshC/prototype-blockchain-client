import argparse
import sys

from blockchain import Blockchain, hash_header, mine
from mempool import Mempool
from merkle_tree import construct_merkle_tree

MINER_ADDRESS = '0x000a89667abeb2e87a42c724757ceee4cdc46eaa'

def produce_block(client: Blockchain, mempool: Mempool, address: str):
    timestamp = client.get_timestamp()
    txs = mempool.find_executable_transactions(timestamp)
    previous_header = client.latest_header()
    height = previous_header['height'] + 1
    difficulty = 1 + height // 50
    mine(height=height,
         previous_block_header_hash=hash_header(previous_header),
         timestamp=client.get_timestamp(),
         transactions_merkle_root=construct_merkle_tree(txs),
         transactions_count=len(txs),
         miner=address,
         difficulty=difficulty,
    )
    
def run_produce_blocks(args):
    """Placeholder for the 'produce-blocks' logic."""
    print("--- Running Command: produce-blocks ---")
    client = Blockchain(args.blockchain_state)
    mempool = Mempool(args.mempool)
    for _ in range(args.num_blocks):
        produce_block(client, mempool, address=MINER_ADDRESS)
    client.write_to_file(args.blockchain_output)
    mempool.write_to_file(args.mempool_output)

def run_get_tx_hash(args):
    """Placeholder for the 'get-tx-hash' logic."""
    print("--- Running Command: get-tx-hash ---")
    print(f"Loading state from: {args.blockchain_state}")
    print(f"Looking for transaction hash in block {args.block_height}, index {args.tx_index}")
    client = Blockchain(args.blockchain_state)
    tx_hash = client.get_transaction_hash(args.block_height, args.tx_index)
    print(f"Transaction Hash: {tx_hash}")

def run_generate_proof(args):
    """Placeholder for the 'generate-proof' logic."""
    print("--- Running Command: generate-proof ---")
    print(f"Loading state from: {args.blockchain_state}")
    print(f"Generating proof for block {args.block_height}, transaction {args.tx_hash}")
    print(f"Saving proof to: {args.output}")
    # Example logic:
    # client = Blockchain.read_from_file(args.blockchain_state)
    # proof = client.generate_merkle_proof(args.block_height, args.tx_hash)
    # save_json(proof, args.output)

def run_verify_proof(args):
    """Placeholder for the 'verify-proof' logic."""
    print("--- Running Command: verify-proof ---")
    print(f"Loading state from: {args.blockchain_state}")
    print(f"Verifying proof file: {args.proof_file}")
    # Example logic:
    # client = Blockchain.read_from_file(args.blockchain_state)
    # proof = load_json(args.proof_file)
    # is_valid = client.verify_merkle_proof(proof)
    # print(f"Proof valid: {is_valid}")

def run_generate_txs(args):
    """Placeholder for the 'generate-txs' logic."""
    print("--- Running Command: generate-txs ---")
    print(f"Loading accounts from: {args.accounts}")
    print(f"Generating {args.num_txs} new transactions...")
    print(f"Saving new mempool to: {args.output}")
    # Example logic:
    # keys = load_keys(args.accounts)
    # new_txs = generate_transactions(args.num_txs, keys)
    # save_mempool(new_txs, args.output)

# --- ARGUMENT PARSING SETUP ---

def create_parser():    
    parser = argparse.ArgumentParser(
        formatter_class=argparse.RawTextHelpFormatter
    )

    parser.add_argument(
        '--blockchain-state',
        type=str,
        required=True,
        help='Path to the initial blockchain state file (e.g., ./data/blockchain.json.gz)'
    )

    # Setup for subcommands
    subparsers = parser.add_subparsers(
        dest='command', 
        required=True,
        title='Available Commands',
        description='The commands available to interact with the blockchain state and mempool.'
    )

    # 2. 'produce-blocks' subcommand
    parser_produce = subparsers.add_parser(
        'produce-blocks', 
        help='Produce a specified number of new blocks.'
    )
    parser_produce.add_argument(
        '--mempool',
        type=str,
        required=True,
        help='Path to the initial mempool file (e.g., ./data/mempool.json.gz)'
    )
    parser_produce.add_argument(
        '--blockchain-output',
        type=str,
        required=True,
        help='Path to save the new blockchain state (e.g., new-blockchain.json.gz)'
    )
    parser_produce.add_argument(
        '--mempool-output',
        type=str,
        required=True,
        help='Path to save the updated mempool (e.g., new-mempool.json.gz)'
    )
    parser_produce.add_argument(
        '-n',
        '--num-blocks',
        type=int,
        required=True,
        help='Number of blocks to produce.'
    )
    parser_produce.set_defaults(func=run_produce_blocks)

    # 3. 'get-tx-hash' subcommand
    parser_get_hash = subparsers.add_parser(
        'get-tx-hash', 
        help='Get the hash of a transaction at a specific block height and index.'
    )
    parser_get_hash.add_argument(
        'block_height',
        type=int,
        help='The height of the block.'
    )
    parser_get_hash.add_argument(
        'tx_index',
        type=int,
        help='The index of the transaction within the block (0-indexed).'
    )
    parser_get_hash.set_defaults(func=run_get_tx_hash)

    # 4. 'generate-proof' subcommand
    parser_gen_proof = subparsers.add_parser(
        'generate-proof', 
        help='Generate the Merkle inclusion proof for a transaction.'
    )
    parser_gen_proof.add_argument(
        'block_height',
        type=int,
        help='The height of the block containing the transaction.'
    )
    parser_gen_proof.add_argument(
        'tx_hash',
        type=str,
        help='The hash of the transaction (e.g., 0x1a78...).'
    )
    parser_gen_proof.add_argument(
        '-o',
        '--output',
        type=str,
        required=True,
        help='Path to save the generated proof file (e.g., proof.json)'
    )
    parser_gen_proof.set_defaults(func=run_generate_proof)

    # 5. 'verify-proof' subcommand
    parser_verify = subparsers.add_parser(
        'verify-proof', 
        help='Verify a Merkle inclusion proof.'
    )
    parser_verify.add_argument(
        'proof_file',
        type=str,
        help='Path to the proof file to verify (e.g., proof.json).'
    )
    parser_verify.set_defaults(func=run_verify_proof)

    # 6. 'generate-txs' subcommand
    parser_gen_txs = subparsers.add_parser(
        'generate-txs', 
        help='Generate new transactions and save them to a new mempool file.'
    )
    parser_gen_txs.add_argument(
        '-n',
        '--num-txs',
        type=int,
        required=True,
        help='Number of transactions to generate.'
    )
    parser_gen_txs.add_argument(
        '-o',
        '--output',
        type=str,
        required=True,
        help='Path to save the new mempool file (e.g., new-mempool.json.gz)'
    )
    parser_gen_txs.add_argument(
        '-a',
        '--accounts',
        type=str,
        required=True,
        help='Path to the accounts/keys file (e.g., data/keys.json.gz)'
    )
    parser_gen_txs.set_defaults(func=run_generate_txs)

    return parser

def main():
    parser = create_parser()
    
    if len(sys.argv) == 1:
        parser.print_help(sys.stderr)
        sys.exit(1)

    args = parser.parse_args()
    
    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
