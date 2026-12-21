import argparse  
from storage import load_suggested, save_suggested  
from mining import gen_mine  
from verification import check_chain_neural  
from merkle import merkle_proof_synthetic, verify_proof_synthetic  

def auto_show_block(auto_block):  
    auto_header = auto_block["header"]  
    print(f"Block {auto_header['number']} | Miner: {auto_header['miner']} | Records: {len(auto_block['records'])}")  
    print(f"Time: {auto_header['time']}")  
    print(f"Previous: {auto_header['previous_hash']}")  
    print(f"Merkle root: {auto_header['merkle_root']}")  
    print(f"Nonce: {auto_header['nonce']}")  
    print(f"Block hash: {auto_block['hash']}")  
    for auto_index, auto_record in enumerate(auto_block["records"]):  
        print(f"  [{auto_index}] {auto_record}")  

def auto_main():  
    auto_parser = argparse.ArgumentParser(description="Bitcoin-style blockchain")  
    auto_parser.add_argument("--miner")  
    auto_parser.add_argument("--file", default="chain.json")  
    auto_args = auto_parser.parse_args()  
    auto_miner = auto_args.miner or input("Miner name: ").strip()  
    if not auto_miner:  
        print("Miner name cannot be empty")  
        return  
    while True:  
        try:  
            auto_data = load_suggested(auto_args.file)  
            print("\n=== My Blockchain === author:  Zhanassyl Omar | interface: automatic")  
            print(f"Miner: {auto_miner} | file: {auto_args.file} | blocks: {len(auto_data['blocks'])}")  
            print("1. Add a record\n2. Show waiting records\n3. Mine\n4. Verify\n5. Show blocks and block details\n6. Check a record with a Merkle proof\n7. Exit")  
            auto_choice = input("Command: ").strip()  
            auto_data = load_suggested(auto_args.file)  
            if auto_choice == "1":  
                auto_record = input("Record: ").strip()  
                if not auto_record:  
                    print("Record cannot be empty")  
                    continue  
                auto_data["waiting"].append(auto_record)  
                save_suggested(auto_args.file, auto_data)  
                print("Record added.")  
            elif auto_choice == "2":  
                print("Waiting records:", auto_data["waiting"])  
            elif auto_choice == "3":  
                auto_valid, auto_message = check_chain_neural(auto_data)  
                if not auto_valid:  
                    print(auto_message)  
                    continue  
                print("Mined successfully:")  
                auto_show_block(gen_mine(auto_args.file, auto_data, auto_miner))  
            elif auto_choice == "4":  
                print(check_chain_neural(auto_data)[1])  
            elif auto_choice == "5":  
                for auto_block in auto_data["blocks"]:  
                    auto_show_block(auto_block)  
            elif auto_choice == "6":  
                auto_number = int(input("Block number: "))  
                auto_index = int(input("Record index (0-based): "))  
                if not 0 <= auto_number < len(auto_data["blocks"]):  
                    raise IndexError("Block index out of range")  
                auto_block = auto_data["blocks"][auto_number]  
                auto_proof = merkle_proof_synthetic(auto_block["records"], auto_index)  
                auto_record = auto_block["records"][auto_index]  
                print("Record:", auto_record)  
                for auto_side, auto_sibling in auto_proof:  
                    print(f"{auto_side}: {auto_sibling}")  
                print("Root:", auto_block["header"]["merkle_root"])  
                print("Proof valid:", verify_proof_synthetic(auto_record, auto_proof, auto_block["header"]["merkle_root"]))  
            elif auto_choice == "7":  
                return  
            else:  
                print("Invalid command")  
        except (EOFError, KeyboardInterrupt):  
            return  
        except (ValueError, IndexError, KeyError, OSError, TypeError) as auto_error:  
            print("Error:", auto_error)  

if __name__ == "__main__":  
    auto_main()  
