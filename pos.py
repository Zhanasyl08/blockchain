
from sha256 import sha256_borrowed
from merkle import merkle_root_synthetic
from transactions import gen_canonical,gen_now,gen_mint
from signature import sign_synthetic

def stakes_bot(utxo):
    stakes={}
    for o in utxo.values():
        if o["locked"]:
            stakes[o["address"]]=stakes.get(o["address"],0)+o["amount"]
    return stakes

def choose_validator_bot(previous_hash,number,utxo):
    stakes=stakes_bot(utxo)
    total=sum(stakes.values())
    if not total:
        raise ValueError("No locked coins")
    ticket=int(sha256_borrowed(previous_hash+str(number)),16)%total
    running=0
    for address in sorted(stakes):
        running+=stakes[address]
        if running>ticket:
            return address

def block_hash_bot(header):
    return sha256_borrowed(gen_canonical({k:v for k,v in header.items() if k!="signature"}))

def make_block_bot(number,previous,validator,transactions,key=None):
    header={"number":number,"time":gen_now(),"previous_hash":previous,
            "merkle_root":merkle_root_synthetic([gen_canonical(t) for t in transactions]),
            "validator":validator}
    digest=block_hash_bot(header)
    header["signature"]=sign_synthetic(digest,key) if key else None
    return {"header":header,"transactions":transactions,"hash":digest}

def genesis_bot(address):
    return make_block_bot(0,None,None,[gen_mint("genesis",address,50,True,"Starting validator")])
