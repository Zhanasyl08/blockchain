# Blockchain Technologies 1 — Assignment 1

Zhanassyl Omar | SE-2538

Educational Python implementation of Bitcoin-style mining. ** Dont use with real one **

## Run (Python 3.9+; no external requirements)

Open two terminals in this folder:

```sh
python client.py --miner Miner1 --file chain.json
python client.py --miner Miner2 --file chain.json
```

In client 1 choose 1 three times, then enter the records:

- Alice -> Bob: 30
- Bob -> Carol: 15
- Carol -> Alice: 5

Choose 3 (Mine). In client 2 choose 4 (Verify), then add another record and mine. Verify in client 1. Mine once more for three mined blocks. Choose 5 to display all blocks; choose 6 with block number 1 and record index 1 to validate a Merkle proof. Copy chain.json as a backup and edit an old record in chain.json manually. Verify again and restore the backup afterwards.

```sh
python -m unittest -v test
```

## Structure

- sha256.py: one SHA-256 implementation (32-bit rotations, padding, message schedule and compression), imported by the other modules.
- merkle.py: hashes records, constructs root and creates/verifies proofs; odd nodes are duplicated. Pair inputs are lowercase hexadecimal text.
- storage.py: builds blocks, serializes headers deterministically, loads and saves one JSON file.
- mining.py: adds reward 50, increments nonce from zero until hash begins with 00, saves block.
- verification.py: checks block order, previous hash, Merkle root, header hash and Proof of Work.
- client.py: automatic console client with seven commands.
- test.py: expected SHA-256/Merkle vectors, odd-tree proof, shared data, mining, tamper detection.

Codes written by myself, I asked ChatGPT for architechture and explaining any of the tasks. Also i searched any codes ( functions almost ) to write with right syntax.

## Limits

There is no network, identity validation, balances, digital signatures or protection against simultaneous writes or an attacker re-mining an entire chain. The two-client scenario assumes sequential commands. The SHA-256 algorithm is implemented once, without hashlib or other cryptographic modules. The genesis block uses null for its previous hash and is exempt from Proof of Work.
