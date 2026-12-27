
from transactions import gen_apply,gen_canonical
from merkle import merkle_root_synthetic
from pos import block_hash_bot,choose_validator_bot
from signature import verify_synthetic
from wallet import public_from_address_artificial

def check_chain_llm(data):
    utxo,seen,accounts={},set(),set()
    blocks=data["blocks"]
    prev=None
    if not blocks:
        raise ValueError("Block 0: missing genesis")
    for number,block in enumerate(blocks):
        try:
            h=block["header"]
            txs=block["transactions"]
            if h["number"]!=number or h["previous_hash"]!=prev:
                raise ValueError("Wrong number or previous hash")
            if not txs or h["merkle_root"]!=merkle_root_synthetic([gen_canonical(t) for t in txs]):
                raise ValueError("Wrong Merkle root")
            if block["hash"]!=block_hash_bot(h):
                raise ValueError("Wrong block hash")
            if number==0:
                if h["validator"] is not None or h["signature"] is not None or len(txs)!=1 or txs[0]["type"]!="genesis":
                    raise ValueError("Invalid genesis")
                allowed={"genesis"}
            else:
                validator=choose_validator_bot(prev,number,utxo)
                if h["validator"]!=validator:
                    raise ValueError("Wrong validator")
                if not verify_synthetic(block["hash"],h["signature"],public_from_address_artificial(validator)):
                    raise ValueError("Wrong validator signature")
                rewards=[tx for tx in txs if tx["type"]=="reward"]
                if len(rewards)!=1 or rewards[0]["outputs"][0]["address"]!=validator:
                    raise ValueError("Wrong reward")
                allowed={"faucet","reward","transfer","stake","unstake"}
            for tx in txs:
                gen_apply(tx,utxo,seen,accounts,allowed)
            if sum(o["amount"] for o in utxo.values())!=50+100*(len(accounts)-1)+10*number:
                raise ValueError("Total supply mismatch")
            prev=block["hash"]
        except (ValueError,KeyError,TypeError,IndexError,AttributeError) as e:
            raise ValueError(f"Block {number}: {e} (llm)") from e
    return utxo,seen,accounts

def verify_chain_llm(data):
    try:
        utxo,_,_=check_chain_llm(data)
        return True,f"Blockchain valid; total coins = {sum(o['amount'] for o in utxo.values())}"
    except (ValueError,KeyError,TypeError) as e:
        return False,str(e)
