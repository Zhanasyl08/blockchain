import argparse,json
from pathlib import Path
from ledger import *
from transactions import gen_balances,gen_canonical
from merkle import merkle_proof_synthetic,verify_proof_synthetic
from wallet import load_wallet_artificial,save_wallet_artificial
from verification import verify_chain_llm

def va_name(data,address):
    return data["names"].get(address,address[:12]+"...")

def va_address(data,name):
    for address,label in data["names"].items():
        if name in (label,address):
            return address
    raise ValueError("Unknown account")

def va_show(data):
    utxo,_,accounts=check_chain_llm(data)
    for address in sorted(accounts | set(data["names"])):
        a,l=gen_balances(utxo,address)
        print(f"{va_name(data,address):20} Available: {a:5} Locked: {l:5}  {address[:12]}...{address[-8:]}")

def va_block(block):
    print(json.dumps(block,indent=2))

def va_history(data,address):
    outputs={}
    for block in data["blocks"]:
        for tx in block["transactions"]:
            received=sum(o["amount"] for o in tx["outputs"] if o["address"]==address)
            spent=sum(outputs.get((i["txid"],i["index"]),{}).get("amount",0) for i in tx["inputs"]
                      if outputs.get((i["txid"],i["index"]),{}).get("address")==address)
            if received or spent:
                print(f"Block {block['header']['number']} | {tx['type']} | net {received-spent:+} | {tx['id']}")
            for i,o in enumerate(tx["outputs"]):
                outputs[(tx["id"],i)]=o

def va_main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--file",default="chain_pos.json")
    parser.add_argument("--wallet",default="wallet_local.json")
    args=parser.parse_args()
    if not Path(args.file).exists():
        wallet=load_wallet_artificial(args.wallet)
        data=initialize_artificial(wallet)
        save_wallet_artificial(args.wallet,wallet)
        save_artificial(args.file,data)
    while True:
        try:
            data=load_artificial(args.file)
            wallet=load_wallet_artificial(args.wallet)
            print("\n=== Blockchain Assignment 2 | Proof of Stake ===")
            print(f"File: {args.file} | Wallet: {args.wallet} | Blocks: {len(data['blocks'])}")
            print("1 Create account   2 Accounts/balances   3 Send coins")
            print("4 Stake   5 Unstake   6 Create block   7 Verify")
            print("8 Blocks   9 Transaction search   10 Account history")
            print("11 Waiting list   12 Merkle proof   0 Exit")
            print("View: virtual assistant")
            cmd=input("Command: ").strip()
            if cmd=="0":
                return
            if cmd=="1":
                name=input("Account name: ").strip()
                print("Address:",register_artificial(data,wallet,name))
                save_wallet_artificial(args.wallet,wallet)
                save_artificial(args.file,data)
                print("Faucet queued (100 coins)")
            elif cmd=="2":
                va_show(data)
            elif cmd in ("3","4","5"):
                sender=va_address(data,input("Sender/account name: ").strip())
                receiver=va_address(data,input("Receiver name: ").strip()) if cmd=="3" else sender
                amount=int(input("Amount: "))
                note=input("Note: ") if cmd=="3" else ""
                tx=spend_artificial(data,wallet,{"3":"transfer","4":"stake","5":"unstake"}[cmd],sender,receiver,amount,note)
                save_artificial(args.file,data)
                print("Queued:",tx["id"])
            elif cmd=="6":
                selected=next_artificial(data)
                print("Selected validator:",va_name(data,selected))
                block=append_artificial(data,wallet)
                save_artificial(args.file,data)
                print("Created block",block["header"]["number"],block["hash"])
            elif cmd=="7":
                print(verify_chain_llm(data)[1])
            elif cmd=="8":
                for b in data["blocks"]:
                    print(b["header"]["number"],va_name(data,b["header"]["validator"]),b["hash"])
                n=int(input("Block number: "))
                if not 0<=n<len(data["blocks"]):
                    raise ValueError("Block number out of range")
                va_block(data["blocks"][n])
            elif cmd=="9":
                txid=input("Transaction ID: ").strip()
                found=False
                for n,txs in [(b["header"]["number"],b["transactions"]) for b in data["blocks"]]+[("waiting",data["waiting"])]:
                    for tx in txs:
                        if tx["id"]==txid:
                            print("Block:",n,"Status:","waiting" if n=="waiting" else "confirmed")
                            print(json.dumps(tx,indent=2))
                            found=True
                if not found:
                    print("Transaction not found")
            elif cmd=="10":
                va_history(data,va_address(data,input("Account: ").strip()))
            elif cmd=="11":
                print(json.dumps(data["waiting"],indent=2))
            elif cmd=="12":
                n=int(input("Block number: "))
                i=int(input("Transaction index: "))
                if not 0<=n<len(data["blocks"]):
                    raise ValueError("Block out of range")
                b=data["blocks"][n]
                records=[gen_canonical(t) for t in b["transactions"]]
                proof=merkle_proof_synthetic(records,i)
                print("Proof:",proof)
                print("Root:",b["header"]["merkle_root"])
                print("Proof valid:",verify_proof_synthetic(records[i],proof,b["header"]["merkle_root"]))
            else:
                print("Invalid command")
        except (EOFError,KeyboardInterrupt):
            return
        except (ValueError,KeyError,IndexError,OSError,TypeError) as e:
            print("Rejected:",e)
        print("View: virtual assistant")

if __name__=="__main__":
    va_main()
