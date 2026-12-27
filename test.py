
import unittest,copy
from rsa import *
from signature import *
from ledger import *
from transactions import *
from verification import verify_chain_llm
from demo import scenario,rehash
from merkle import merkle_proof_synthetic,verify_proof_synthetic,merkle_root_synthetic

class Assignment2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pub,cls.priv=generate_keys_lm()
        cls.other,cls.other_private=generate_keys_lm()
        cls.wallet={}
        cls.data=initialize_artificial(cls.wallet)
        cls.v=cls.wallet["Victor_bot"]["address"]
        cls.a=register_artificial(cls.data,cls.wallet,"Alice_artificial")
        cls.b=register_artificial(cls.data,cls.wallet,"Bob_artificial")
        append_artificial(cls.data,cls.wallet)

    def test_rsa_small(self):
        self.assertEqual(modexp_lm(65,17,3233),2790)
        self.assertEqual(modexp_lm(2790,2753,3233),65)
        self.assertEqual(inverse_lm(17,3120),2753)
        self.assertFalse(is_prime_lm(561))
        self.assertTrue(is_prime_lm(65537))

    def test_rsa_text(self):
        msg="Hello Қазақстан "*20
        enc=encrypt_lm(msg,self.pub)
        self.assertEqual(decrypt_lm(enc,self.priv),msg)
        try:
            wrong=decrypt_lm(enc,self.other_private)
        except (ValueError,UnicodeError):
            return
        self.assertNotEqual(wrong,msg)

    def test_signatures(self):
        sig=sign_synthetic("abc",self.priv)
        self.assertTrue(verify_synthetic("abc",sig,self.pub))
        self.assertFalse(verify_synthetic("abd",sig,self.pub))
        self.assertFalse(verify_synthetic("abc",sig,self.other))

    def test_hash_merkle(self):
        self.assertEqual(sha256_borrowed("abc"),"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        records=["a","b","c"]
        self.assertTrue(verify_proof_synthetic("c",merkle_proof_synthetic(records,2),merkle_root_synthetic(records)))

    def test_transfer_and_pending_double_spend(self):
        data=copy.deepcopy(self.data)
        tx=spend_artificial(data,self.wallet,"transfer",self.a,self.b,30)
        with self.assertRaises(ValueError):
            queue_artificial(data,tx)
        with self.assertRaises(ValueError):
            spend_artificial(data,self.wallet,"transfer",self.a,self.b,500)
        append_artificial(data,self.wallet)
        u,_,_=check_chain_llm(data)
        self.assertEqual(gen_balances(u,self.a),(70,0))
        self.assertEqual(gen_balances(u,self.b),(130,0))

    def test_staking(self):
        data=copy.deepcopy(self.data)
        spend_artificial(data,self.wallet,"stake",self.b,self.b,50)
        append_artificial(data,self.wallet)
        u,_,_=check_chain_llm(data)
        self.assertEqual(gen_balances(u,self.b),(50,50))
        with self.assertRaises(ValueError):
            spend_artificial(data,self.wallet,"transfer",self.b,self.a,100)
        spend_artificial(data,self.wallet,"unstake",self.b,self.b,20)
        append_artificial(data,self.wallet)
        u,_,_=check_chain_llm(data)
        self.assertEqual(gen_balances(u,self.b)[1],30)

    def test_last_stake(self):
        data=copy.deepcopy(self.data)
        with self.assertRaises(ValueError):
            spend_artificial(data,self.wallet,"unstake",self.v,self.v,50)

    def test_validation_attacks(self):
        data=copy.deepcopy(self.data)
        spend_artificial(data,self.wallet,"transfer",self.a,self.b,30)
        append_artificial(data,self.wallet)
        for mode in range(4):
            x=copy.deepcopy(data)
            block=x["blocks"][2]
            tx=block["transactions"][0]
            if mode==0: tx["outputs"][0]["amount"]+=1
            elif mode==1: block["transactions"].insert(1,copy.deepcopy(tx))
            elif mode==2: tx["inputs"][0]["signature"]=0
            else: block["header"]["validator"]=self.b
            rehash(block,self.wallet)
            self.assertFalse(verify_chain_llm(x)[0])
        self.assertTrue(verify_chain_llm(data)[0])

    def test_invalid_output_owner_sum_and_duplicate(self):
        u,s,a=check_chain_llm(self.data)
        valid=gen_spend("transfer",self.a,self.b,30,u,key_for_artificial(self.wallet,self.a))
        for mode in range(5):
            tx=copy.deepcopy(valid)
            if mode==0: tx["outputs"][0]["amount"]=0
            elif mode==1: tx["outputs"][0]["amount"]=31
            elif mode==2: tx["sender"]=self.b
            elif mode==3: tx["inputs"].append(dict(tx["inputs"][0]))
            else: tx["inputs"][0]["index"]=999
            tx["id"]=gen_id(tx)
            for i in tx["inputs"]:
                i["signature"]=sign_synthetic(gen_canonical(gen_body(tx)),key_for_artificial(self.wallet,self.a))
            with self.assertRaises(ValueError):
                gen_apply(tx,dict(u),set(s),set(a),{"transfer"})

if __name__=="__main__":
    unittest.main()
