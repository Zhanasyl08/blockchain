from storage import make_block_suggested, header_hash_suggested, save_suggested  

def gen_mine(gen_path, gen_data, gen_miner):  
    gen_records = [f"reward  -> {gen_miner}: 50"] + gen_data["waiting"]  
    gen_block = make_block_suggested(len(gen_data["blocks"]), gen_data["blocks"][-1]["hash"], gen_miner, gen_records)  
    gen_header = gen_block["header"]  
    while not gen_block["hash"].startswith("00"):  
        gen_header["nonce"] += 1  
        gen_block["hash"] = header_hash_suggested(gen_header)  
    gen_data["blocks"].append(gen_block)  
    gen_data["waiting"] = []  
    save_suggested(gen_path, gen_data)  
    return gen_block  
