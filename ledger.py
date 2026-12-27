
import json,os
from pathlib import Path
from transactions import gen_apply,gen_mint,gen_spend
from pos import genesis_bot,choose_validator_bot,make_block_bot
from verification import check_chain_llm
from wallet import key_for_artificial,create_account_artificial

def load_artificial(path):
    return json.loads(Path(path).read_text())

def save_artificial(path,data):
    p=Path(path)
    tmp=p.with_suffix(p.suffix+".tmp")
    tmp.write_text(json.dumps(data,indent=2))
    os.replace(tmp,p)

def initialize_artificial(wallet):
    address=create_account_artificial(wallet,"Victor_bot")
    return {"blocks":[genesis_bot(address)],"waiting":[],"names":{address:"Victor_bot"}}

def pending_artificial(data):
    utxo,seen,accounts=check_chain_llm(data)
    for tx in data["waiting"]:
        gen_apply(tx,utxo,seen,accounts,{"faucet","transfer","stake","unstake"})
    return utxo,seen,accounts

def queue_artificial(data,tx):
    utxo,seen,accounts=pending_artificial(data)
    gen_apply(tx,utxo,seen,accounts,{"faucet","transfer","stake","unstake"})
    data["waiting"].append(tx)

def register_artificial(data,wallet,name):
    if name in data["names"].values():
        raise ValueError("Name already used")
    address=create_account_artificial(wallet,name)
    queue_artificial(data,gen_mint("faucet",address,100,note="New account"))
    data["names"][address]=name
    return address

def spend_artificial(data,wallet,kind,sender,receiver,amount,note=""):
    utxo,_,_=pending_artificial(data)
    # Only confirmed outputs can be selected; pending spends reserve them.
    confirmed,_,_=check_chain_llm(data)
    spendable={ref:o for ref,o in utxo.items() if ref in confirmed}
    tx=gen_spend(kind,sender,receiver,amount,spendable,key_for_artificial(wallet,sender),note)
    queue_artificial(data,tx)
    return tx

def next_artificial(data):
    utxo,_,_=check_chain_llm(data)
    return choose_validator_bot(data["blocks"][-1]["hash"],len(data["blocks"]),utxo)

def append_artificial(data,wallet):
    pending_artificial(data)
    validator=next_artificial(data)
    key=key_for_artificial(wallet,validator)
    txs=list(data["waiting"])+[gen_mint("reward",validator,10,note="Block reward")]
    block=make_block_bot(len(data["blocks"]),data["blocks"][-1]["hash"],validator,txs,key)
    candidate={**data,"blocks":data["blocks"]+[block],"waiting":[]}
    check_chain_llm(candidate)
    data.update(candidate)
    return block
