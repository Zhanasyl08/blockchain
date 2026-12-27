 Educational textbook RSA only.
import random

def modexp_lm(base, exponent, modulus):
    result = 1
    base %= modulus
    while exponent:
        if exponent & 1:
            result = result * base % modulus
        base = base * base % modulus
        exponent >>= 1
    return result

def gcd_lm(a, b):
    while b:
        a, b = b, a % b
    return a

def inverse_lm(a, m):
    old_r, r, old_s, s = a, m, 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q*r
        old_s, s = s, old_s - q*s
    if old_r != 1:
        raise ValueError("No modular inverse")
    return old_s % m

def is_prime_lm(n, rounds=20):
    if n < 2:
        return False
    for p in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % p == 0:
            return n == p
    d, s = n-1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        a = random.SystemRandom().randrange(2,n-1)
        x = modexp_lm(a,d,n)
        if x in (1,n-1):
            continue
        for _ in range(s-1):
            x = x*x % n
            if x == n-1:
                break
        else:
            return False
    return True

def prime_lm(bits):
    rng = random.SystemRandom()
    while True:
        p = rng.getrandbits(bits) | (1 << (bits-1)) | 1
        if is_prime_lm(p):
            return p

def generate_keys_lm(bits=512):
    if bits < 512:
        raise ValueError("RSA requires >=512 bits")
    while True:
        p, q = prime_lm(bits//2), prime_lm(bits-bits//2)
        n, phi, e = p*q, (p-1)*(q-1), 65537
        if p != q and n.bit_length() >= bits and gcd_lm(e,phi)==1:
            return (n,e), (n,inverse_lm(e,phi))

def encrypt_lm(message, public_key):
    n,e = public_key
    limit = (n.bit_length()-1)//8-1
    if limit < 1:
        raise ValueError("Key too small for text")
    data = message.encode("utf-8")
    return [modexp_lm(int.from_bytes(b"\x01"+data[i:i+limit],"big"),e,n)
            for i in range(0,len(data),limit)]

def decrypt_lm(ciphertext, private_key):
    n,d = private_key
    result = bytearray()
    for x in ciphertext:
        if type(x) is not int or not 0 <= x < n:
            raise ValueError("Invalid ciphertext")
        m = modexp_lm(x,d,n)
        raw = m.to_bytes(max(1,(m.bit_length()+7)//8),"big")
        if raw[:1] != b"\x01":
            raise ValueError("Wrong key or invalid ciphertext")
        result.extend(raw[1:])
    return result.decode("utf-8")
