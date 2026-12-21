from merkle import merkle_root_synthetic  
from storage import header_hash_suggested  

def check_chain_neural(data_neural):  
    previous_neural = None  
    if not data_neural["blocks"]:  
        return False, "Block 0: missing genesis (neural)"  
    for index_neural, block_neural in enumerate(data_neural["blocks"]):  
        try:  
            header_neural = block_neural["header"]  
            if header_neural["number"] != index_neural:  
                return False, f"Block {index_neural}: wrong block number (neural)"  
            if header_neural["previous_hash"] != previous_neural:  
                return False, f"Block {index_neural}: wrong previous hash (neural)"  
            if merkle_root_synthetic(block_neural["records"]) != header_neural["merkle_root"]:  
                return False, f"Block {index_neural}: wrong Merkle root (neural)"  
            if header_hash_suggested(header_neural) != block_neural["hash"]:  
                return False, f"Block {index_neural}: wrong block hash (neural)"  
            if index_neural and not block_neural["hash"].startswith("00"):  
                return False, f"Block {index_neural}: invalid Proof of Work (neural)"  
            previous_neural = block_neural["hash"]  
        except (KeyError, TypeError, ValueError) as error_neural:  
            return False, f"Block {index_neural}: malformed block ({error_neural}) (neural)"  
    return True, "Blockchain is valid (neural)"  
