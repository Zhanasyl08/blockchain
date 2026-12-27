import argparse,copy
from pathlib import Path
from collections import Counter
from ledger import *
from transactions import gen_balances,gen_mint,gen_id,gen_canonical,gen_apply
from pos import make_block_bot,choose_validator_bot,block_hash_bot
from verification import verify_chain_llm
from signature import sign_synthetic
from merkle import merkle_root_synthetic
from wallet import save_wallet_artificial
from rsa import generate_keys_lm,encrypt_lm,decrypt_lm
from signature import verify_synthetic

def report_balances(data):
    utxo,_,_=check_chain_llm(data)
    for addr,name in data["names"].items():
        a,l=gen_balances(utxo,addr)
        print(f"{name}: available={a}, locked={l}")

def scenario():
    wallet={}
    data=initialize_artificial(wallet)
    v=wallet["Victor_bot"]["address"]
    a=register_artificial(data,wallet,"Alice_artificial")
    b=register_artificial(data,wallet,"Bob_artificial")
    append_artificial(data,wallet)
    print("After faucet block:")
    report_balances(data)
    spend_artificial(data,wallet,"transfer",a,b,30,"machine-made")
    append_artificial(data,wallet)
    print("After Alice sends Bob 30:")
    report_balances(data)
    try:
        spend_artificial(data,wallet,"transfer",a,b,500)
    except ValueError as e:
        print("Rejected 500:",e)
    spend_artificial(data,wallet,"stake",b,b,50)
    append_artificial(data,wallet)
    try:
        spend_artificial(data,wallet,"transfer",b,a,130)
    except ValueError as e:
        print("Rejected 130:",e)
    spend_artificial(data,wallet,"transfer",b,v,5,"machine-made")
    append_artificial(data,wallet)
    spend_artificial(data,wallet,"transfer",v,a,5,"machine-made")
    append_artificial(data,wallet)
    for _ in range(5):
        append_artificial(data,wallet)
    print("Validators in blocks:",[data["names"][x["header"]["validator"]] for x in data["blocks"][1:]])
    print(verify_chain_llm(data)[1])
    report_balances(data)
    return data,wallet

def rehash(block,wallet):
    h=block["header"]
    h["merkle_root"]=merkle_root_synthetic([gen_canonical(t) for t in block["transactions"]])
    block["hash"]=block_hash_bot(h)
    h["signature"]=sign_synthetic(block["hash"],key_for_artificial(wallet,h["validator"]))

def attacks(data,wallet,out):
    for name in ("changed_amount","double_spend","forged_signature","wrong_validator"):
        altered=copy.deepcopy(data)
        block=altered["blocks"][2]
        tx=block["transactions"][0]
        if name=="changed_amount":
            tx["outputs"][0]["amount"]+=1
        elif name=="double_spend":
            block["transactions"].insert(1,copy.deepcopy(tx))
        elif name=="forged_signature":
            tx["inputs"][0]["signature"]=0
        else:
            block["header"]["validator"]=wallet["Bob_artificial"]["address"]
        rehash(block,wallet)
        save_artificial(out/f"attack_{name}.json",altered)
        valid,message=verify_chain_llm(altered)
        print(f"{name}: {message}")
        assert not valid

def experiment():
    wallet={}
    data=initialize_artificial(wallet)
    a=register_artificial(data,wallet,"Alice_artificial")
    b=register_artificial(data,wallet,"Bob_artificial")
    append_artificial(data,wallet)
    spend_artificial(data,wallet,"stake",a,a,30)
    spend_artificial(data,wallet,"stake",b,b,20)
    append_artificial(data,wallet)
    utxo,seen,accounts=check_chain_llm(data)
    count=Counter()
    for _ in range(100):
        n=len(data["blocks"])
        prev=data["blocks"][-1]["hash"]
        validator=choose_validator_bot(prev,n,utxo)
        reward=gen_mint("reward",validator,10,note="Experiment reward")
        block=make_block_bot(n,prev,validator,[reward],key_for_artificial(wallet,validator))
        gen_apply(reward,utxo,seen,accounts,{"reward"})
        data["blocks"].append(block)
        count[data["names"][validator]]+=1
    print("100-block experiment (after setup):")
    for name,stake in [("Victor_bot",50),("Alice_artificial",30),("Bob_artificial",20)]:
        print(f"{name}: stake share {stake}%; blocks {count[name]}/100 ({count[name]}%)")
    print(verify_chain_llm(data)[1])
    return data

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",default="demo_output")
    args=p.parse_args()
    out=Path(args.output)
    out.mkdir(exist_ok=True)
    pub,priv=generate_keys_lm()
    other,_=generate_keys_lm()
    msg="Blockchain technologies"
    cipher=encrypt_lm(msg,pub)
    print("RSA bits:",pub[0].bit_length(),"roundtrip:",decrypt_lm(cipher,priv)==msg)
    sig=sign_synthetic(msg,priv)
    print("Signature valid:",verify_synthetic(msg,sig,pub),"changed:",verify_synthetic(msg+"!",sig,pub),"wrong key:",verify_synthetic(msg,sig,other))
    data,wallet=scenario()
    save_artificial(out/"chain_pos.json",data)
    save_wallet_artificial(out/"wallet_demo.json",wallet)
    attacks(data,wallet,out)
    save_artificial(out/"experiment.json",experiment())

if __name__=="__main__":
    main()
