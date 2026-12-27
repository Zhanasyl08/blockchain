
import json
from pathlib import Path
from rsa import generate_keys_lm

def address_artificial(public):
    return f"{public[0]:x}:{public[1]:x}"

def public_from_address_artificial(address):
    n,e = (int(v,16) for v in address.split(":"))
    if n.bit_length()<512 or e!=65537 or address_artificial((n,e))!=address:
        raise ValueError("Invalid public address")
    return n,e

def load_wallet_artificial(path):
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else {}

def save_wallet_artificial(path,wallet):
    p = Path(path)
    import os
    fd = os.open(str(p)+".tmp",os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,"w") as file:
        json.dump(wallet,file,indent=2)
    os.replace(str(p)+".tmp",p)

def create_account_artificial(wallet,name):
    if not name or name in wallet:
        raise ValueError("Account name must be unique and nonempty")
    public,private = generate_keys_lm()
    address = address_artificial(public)
    wallet[name] = {"address":address,"private":list(private)}
    return address

def key_for_artificial(wallet,address):
    for item in wallet.values():
        if item["address"]==address:
            return tuple(item["private"])
    raise ValueError("This wallet does not own the selected validator/account")
