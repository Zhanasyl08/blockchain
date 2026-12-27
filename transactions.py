
import json
from datetime import datetime, timezone
from sha256 import sha256_borrowed
from signature import sign_synthetic, verify_synthetic
from wallet import public_from_address_artificial

def gen_canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False)

def gen_now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")

def gen_body(tx):
    return {k: ([{a:b for a,b in i.items() if a!="signature"} for i in v] if k=="inputs" else v)
            for k,v in tx.items() if k!="id"}

def gen_id(tx):
    return sha256_borrowed(gen_canonical(gen_body(tx)))

def gen_output(address,amount,locked=False):
    return {"address":address,"amount":amount,"locked":locked}

def gen_transaction(kind,inputs,outputs,note="",sender=None,key=None):
    tx={"type":kind,"inputs":[dict(i) for i in inputs],"outputs":outputs,"note":note,"timestamp":gen_now(),"sender":sender}
    tx["id"]=gen_id(tx)
    if key:
        signature=sign_synthetic(gen_canonical(gen_body(tx)),key)
        for i in tx["inputs"]:
            i["signature"]=signature
    return tx

def gen_mint(kind,address,amount,locked=False,note=""):
    return gen_transaction(kind,[],[gen_output(address,amount,locked)],note)

def gen_balances(utxo,address):
    return tuple(sum(o["amount"] for o in utxo.values() if o["address"]==address and o["locked"]==locked) for locked in (False,True))

def gen_apply(tx,utxo,seen,accounts,kind_allowed):
    kind=tx["type"]
    if kind not in kind_allowed:
        raise ValueError("Transaction type is not allowed here")
    if set(tx)!={"type","inputs","outputs","note","timestamp","sender","id"} or tx["id"]!=gen_id(tx):
        raise ValueError("Invalid transaction ID or fields")
    if tx["id"] in seen:
        raise ValueError("Duplicate transaction / double spend")
    if not isinstance(tx["note"],str) or not isinstance(tx["timestamp"],str) or not tx["outputs"]:
        raise ValueError("Invalid transaction metadata")
    for o in tx["outputs"]:
        if set(o)!={"address","amount","locked"} or type(o["amount"]) is not int or o["amount"]<=0 or type(o["locked"]) is not bool:
            raise ValueError("Amount must be a positive whole number; invalid output")
        public_from_address_artificial(o["address"])
    refs=[]
    if kind in ("genesis","faucet","reward"):
        if tx["inputs"] or tx["sender"] is not None or len(tx["outputs"])!=1:
            raise ValueError("Invalid issuance transaction")
        o=tx["outputs"][0]
        expected={"genesis":(50,True),"faucet":(100,False),"reward":(10,False)}[kind]
        if (o["amount"],o["locked"])!=expected:
            raise ValueError("Wrong issuance amount or lock")
        if kind in ("genesis","faucet"):
            if o["address"] in accounts:
                raise ValueError("Account already received initial coins")
            accounts.add(o["address"])
        elif o["address"] not in accounts:
            raise ValueError("Reward to unknown account")
    else:
        sender=tx["sender"]
        if sender not in accounts or not tx["inputs"]:
            raise ValueError("Unknown sender or missing inputs")
        total=0
        for i in tx["inputs"]:
            if set(i)!={"txid","index","signature"} or type(i["index"]) is not int:
                raise ValueError("Invalid input")
            ref=(i["txid"],i["index"])
            if ref in refs:
                raise ValueError("Double spend in transaction")
            if ref not in utxo:
                raise ValueError("Input missing or already spent")
            o=utxo[ref]
            if o["address"]!=sender:
                raise ValueError("Input does not belong to sender")
            if o["locked"]!=(kind=="unstake"):
                raise ValueError("Locked output cannot be spent by transfer/stake; unstake requires locked input")
            if not verify_synthetic(gen_canonical(gen_body(tx)),i["signature"],public_from_address_artificial(sender)):
                raise ValueError("Wrong transaction signature")
            refs.append(ref)
            total+=o["amount"]
        if total!=sum(o["amount"] for o in tx["outputs"]):
            raise ValueError("Input and output amounts do not match")
        if any(o["address"] not in accounts for o in tx["outputs"]):
            raise ValueError("Unknown receiver")
        if kind=="transfer" and any(o["locked"] for o in tx["outputs"]):
            raise ValueError("Transfer cannot create locked outputs")
        if kind in ("stake","unstake") and any(o["address"]!=sender for o in tx["outputs"]):
            raise ValueError("Stake/unstake outputs must belong to sender")
        if kind=="stake" and not any(o["locked"] for o in tx["outputs"]):
            raise ValueError("Stake must create locked coins")
        if kind=="unstake":
            unlocked=sum(o["amount"] for o in tx["outputs"] if not o["locked"])
            if not unlocked or sum(o["amount"] for o in utxo.values() if o["locked"])<=unlocked:
                raise ValueError("Unstake would leave no locked coins or unlock nothing")
    for ref in refs:
        del utxo[ref]
    for index,o in enumerate(tx["outputs"]):
        utxo[(tx["id"],index)]=dict(o)
    seen.add(tx["id"])

def gen_spend(kind,sender,receiver,amount,utxo,key,note=""):
    if type(amount) is not int or amount<=0:
        raise ValueError("Amount must be a positive whole number")
    refs=[]
    total=0
    locked=kind=="unstake"
    for ref,o in utxo.items():
        if o["address"]==sender and o["locked"]==locked:
            refs.append({"txid":ref[0],"index":ref[1]})
            total+=o["amount"]
            if total>=amount:
                break
    if total<amount:
        raise ValueError("Insufficient available/locked coins")
    outputs=[gen_output(receiver,amount,kind=="stake")]
    if total>amount:
        outputs.append(gen_output(sender,total-amount,locked))
    return gen_transaction(kind,refs,outputs,note,sender,key)
