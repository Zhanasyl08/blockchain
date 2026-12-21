import json  
import os  
from datetime import datetime, timezone  
from sha256 import sha256_borrowed  
from merkle import merkle_root_synthetic  

def time_suggested():  
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")  

def header_hash_suggested(header_suggested):  
    return sha256_borrowed(json.dumps(header_suggested, sort_keys=True, ensure_ascii=False, separators=(",", ":")))  

def make_block_suggested(number_suggested, previous_suggested, miner_suggested, records_suggested):  
    header_suggested = {"number": number_suggested, "time": time_suggested(), "previous_hash": previous_suggested, "merkle_root": merkle_root_synthetic(records_suggested), "miner": miner_suggested, "nonce": 0}  
    return {"header": header_suggested, "records": list(records_suggested), "hash": header_hash_suggested(header_suggested)}  

def save_suggested(path_suggested, data_suggested):  
    temp_suggested = str(path_suggested) + ".tmp"  
    with open(temp_suggested, "w", encoding="utf-8") as file_suggested:  
        json.dump(data_suggested, file_suggested, indent=2, ensure_ascii=False)  
    os.replace(temp_suggested, path_suggested)  

def load_suggested(path_suggested):  
    if not os.path.exists(path_suggested):  
        genesis_suggested = make_block_suggested(0, None, "Genesis_artificial", ["Zhanassyl Omar ( google search helped)"])  
        save_suggested(path_suggested, {"blocks": [genesis_suggested], "waiting": []})  
    with open(path_suggested, encoding="utf-8") as file_suggested:  
        return json.load(file_suggested)  
