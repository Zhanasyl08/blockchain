import tempfile  
import unittest  
from pathlib import Path  
from sha256 import sha256_borrowed, avalanche_borrowed  
from merkle import merkle_root_synthetic, merkle_proof_synthetic, verify_proof_synthetic  
from storage import load_suggested, save_suggested  
from mining import gen_mine  
from verification import check_chain_neural  

class BlockchainTests(unittest.TestCase):  
    def test_sha_artificial(self):  
        self.assertEqual(sha256_borrowed(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")  
        self.assertEqual(sha256_borrowed("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")  
        self.assertEqual(sha256_borrowed(b"abc"), sha256_borrowed("abc"))  
        self.assertEqual(sha256_borrowed("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"), "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1")  
        self.assertEqual(avalanche_borrowed("abc", "abd"), 122)  

    def test_merkle_artificial(self): 
        self.assertEqual(merkle_root_synthetic(["a"]), sha256_borrowed("a"))  
        self.assertEqual(merkle_root_synthetic(["a", "b"]), "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da")  
        self.assertEqual(merkle_root_synthetic(["a", "b", "c"]), "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38")  
        records_artificial = ["a", "b", "c", "d", "e"]  
        root_artificial = merkle_root_synthetic(records_artificial)  
        for index_artificial, record_artificial in enumerate(records_artificial):  
            proof_artificial = merkle_proof_synthetic(records_artificial, index_artificial)  
            self.assertTrue(verify_proof_synthetic(record_artificial, proof_artificial, root_artificial))  
            self.assertFalse(verify_proof_synthetic("changed", proof_artificial, root_artificial))  

    def test_shared_mining_and_verification_artificial(self):  
        with tempfile.TemporaryDirectory() as directory_artificial:  
            path_artificial = Path(directory_artificial) / "chain.json"  
            data_artificial = load_suggested(path_artificial)  
            self.assertTrue(check_chain_neural(data_artificial)[0])  
            data_artificial["waiting"] = ["Alice -> Bob: 30", "Bob -> Carol: 15", "Carol -> Alice: 5"]  
            save_suggested(path_artificial, data_artificial)  
            block_artificial = gen_mine(path_artificial, load_suggested(path_artificial), "Miner1_artificial")  
            self.assertEqual(len(block_artificial["records"]), 4)  
            self.assertTrue(block_artificial["hash"].startswith("00"))  
            other_artificial = load_suggested(path_artificial)  
            self.assertEqual(other_artificial["waiting"], [])  
            self.assertTrue(check_chain_neural(other_artificial)[0])  
            gen_mine(path_artificial, other_artificial, "Miner2_artificial")  
            current_artificial = load_suggested(path_artificial)  
            self.assertTrue(check_chain_neural(current_artificial)[0])  
            current_artificial["blocks"][1]["records"][1] = "tampered"  
            self.assertEqual(check_chain_neural(current_artificial), (False, "Block 1: wrong Merkle root (neural)"))  

if __name__ == "__main__":  
    unittest.main()  
