# Blockchain Technologies 1 — Assignment 2

Zhanassyl Omar | SE-2538 | Student ID 253322

Educational Proof-of-Stake blockchain in Python 3.9+. **Do not use this code for real money or private data.** Textbook RSA is unpadded, uses small keys, and is not production cryptography. No network, wallet encryption, consensus finality, or concurrent-writer lock. Use one command at a time across the two clients.

## Run locally

From this folder:

```sh
python -m unittest -v test
python demo.py
python client.py --file chain_pos.json --wallet wallet_local.json
```

Open a second terminal:

```sh
python client.py --file chain_pos.json --wallet wallet_local.json
```

Use a separate wallet file if the clients should have different keys. Only the wallet that owns the selected validator can create a block. For the demonstration, sharing the same local wallet makes each selected validator accessible. Never share wallet files outside this educational simulation.

## Demonstration from a fresh chain

1. Client 1 starts the new chain with Victor_bot (50 locked coins).
2. Menu 1: create Alice_artificial; again create Bob_artificial. Menu 6: create block. Menu 2: balances.
3. Menu 3: sender Alice_artificial, receiver Bob_artificial, amount 30, note machine-made. Menu 6 then menu 2: Alice 70, Bob 130, Victor 20 available and 50 locked.
4. Menu 3: try Alice_artificial -> Bob_artificial 500. Rejected.
5. Menu 4: Bob_artificial, 50. Menu 6 then try menu 3: Bob_artificial -> Alice_artificial 130. Rejected.
6. Menu 3: Bob_artificial -> Victor_bot 5, then create block. Menu 3: Victor_bot -> Alice_artificial 5, then create block. Create several more blocks until Victor and Bob have both been selected.
7. Client 2: menu 7 to verify the shared chain; menu 8 to inspect block 2 and other transfer blocks; menu 9 to search a transaction ID; menu 10 to show history; menu 12 to verify a Merkle proof (block 2, transaction index 0).
8. Automated demo creates a separate chain, four tampered copies, and a 100-block experiment. Verify a copy using:

```sh
python client.py --file demo_output/attack_forged_signature.json --wallet demo_output/wallet_demo.json
```

Choose 7. Repeat with attack_changed_amount.json, attack_double_spend.json, attack_wrong_validator.json.

## Design

- sha256.py, merkle.py: unchanged imported Assignment 1 libraries.
- rsa.py: square-and-multiply, extended Euclidean algorithm, Miller-Rabin, RSA key generation and text block encryption.
- signature.py: signs the existing SHA-256 digest using RSA; verifies with public key.
- wallet.py: account creation, public address, local-only private key storage.
- transactions.py: canonical JSON, IDs, signed transactions, UTXO validation, input selection, change and stake locking.
- pos.py: deterministic stake-weighted selection using previous hash and block number, signed headers, genesis.
- verification.py: replay from genesis, verify issuance and signatures, detect invalid blocks and check total supply.
- ledger.py: JSON storage, pending validation, create accounts, transfer, stake, unstake, append blocks.
- client.py: interactive client and explorer. test.py: unit tests. demo.py: reproducible demonstration and attack copies.

Names are display metadata, not consensus identifiers. Full public RSA keys are used as addresses. Pending transactions reserve confirmed outputs; pending incoming funds must first be confirmed. The demo's experiment generates 100 blocks after setup with fixed stakes 50, 30 and 20. Results vary with the random keys and timestamps. Total supply includes available and locked outputs. No built-in cryptographic hashing, modular exponentiation or prime checking is used.

## Source and contribution

- Assignment 1 modules (`sha256.py`, `merkle.py`): reused without modification from the course Assignment 1 implementation.
- Standard library only: Python 3.9+ built-in modules (`unittest`, `json`, `hashlib` only if referenced in non-crypto helpers, `argparse`, etc. — adjust to match your actual imports).
- Author contribution: Zhanassyl Omar implemented the PoS ledger, textbook RSA module, transaction/UTXO validation, CLI client, unit tests, and `demo.py` attack scenarios.
- AI assistance: used for drafting/refactoring helper explanations, brainstorming edge cases for unit tests and tamper scenarios, and reviewing documentation wording; all code was manually inspected, run, and verified via `python -m unittest -v test` and `python demo.py`.
