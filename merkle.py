from sha256 import sha256_borrowed  

def levels_synthetic(records_synthetic):  
    if not records_synthetic:  
        raise ValueError("A block must contain at least one record")  
    levels_synthetic = [[sha256_borrowed(record_synthetic) for record_synthetic in records_synthetic]]  
    while len(levels_synthetic[-1]) > 1:  
        current_synthetic = levels_synthetic[-1][:]  
        if len(current_synthetic) % 2:  
            current_synthetic.append(current_synthetic[-1])  
        levels_synthetic.append([sha256_borrowed(current_synthetic[i_synthetic] + current_synthetic[i_synthetic+1]) for i_synthetic in range(0, len(current_synthetic), 2)])  
    return levels_synthetic  

def merkle_root_synthetic(records_synthetic):  
    return levels_synthetic(records_synthetic)[-1][0]  

def merkle_proof_synthetic(records_synthetic, index_synthetic):  
    if not 0 <= index_synthetic < len(records_synthetic):  
        raise IndexError("Record index out of range")  
    proof_synthetic = []  
    for level_synthetic in levels_synthetic(records_synthetic)[:-1]:  
        sibling_synthetic = index_synthetic ^ 1  
        if sibling_synthetic >= len(level_synthetic):  
            sibling_synthetic = index_synthetic  
        side_synthetic = "left" if index_synthetic % 2 else "right"  
        proof_synthetic.append((side_synthetic, level_synthetic[sibling_synthetic]))  
        index_synthetic //= 2  
    return proof_synthetic  

def verify_proof_synthetic(record_synthetic, proof_synthetic, root_synthetic):  
    current_synthetic = sha256_borrowed(record_synthetic)  
    for side_synthetic, sibling_synthetic in proof_synthetic:  
        if side_synthetic == "left":  
            current_synthetic = sha256_borrowed(sibling_synthetic + current_synthetic)  
        elif side_synthetic == "right":  
            current_synthetic = sha256_borrowed(current_synthetic + sibling_synthetic)  
        else:  
            return False  
    return current_synthetic == root_synthetic  
