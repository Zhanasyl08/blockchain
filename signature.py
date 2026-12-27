
from sha256 import sha256_borrowed
from rsa import modexp_lm

def sign_synthetic(message, private_key):
    n,d = private_key
    return modexp_lm(int(sha256_borrowed(message),16)%n,d,n)

def verify_synthetic(message, signature, public_key):
    n,e = public_key
    return type(signature) is int and 0 <= signature < n and modexp_lm(signature,e,n)==int(sha256_borrowed(message),16)%n
