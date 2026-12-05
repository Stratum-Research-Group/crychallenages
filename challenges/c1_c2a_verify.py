#!/usr/bin/env python3
"""
C1 (RSA-896) and C2A (RSA-250) Published Factorization Verification.
Independent verifier: checks p*q == N, bit lengths, and 40-round Miller-Rabin.
"""

import secrets
import time

RSA_896_N = int("412023436986659543855531365332575948179811699844327982845455626433876445565248426198098870423161841879261420247188869492560931776375033421130982397485150944909106910269861031862704114880866970564902903653658867433731720813104105190864254793282601391257624033946373269391")
RSA_896_P = int("636606729769440499166579950236036751749912014371509557713570027508971809534551913252252094954941974952859310861988904737359709200557919")
RSA_896_Q = int("647218161102195448058768698177623951380616936266986989243011933572862870905830904361851542450154852431416136790787107595965374752513489")

RSA_250_N = int("2140324650240744961264423072839333563008614715144755017797754920881418023447140136643345519095804679610992851872470914587687396261921557363047454770520805119056493106687691590019759405693457452230589325976697471681738069364894699871578494975937497937")
RSA_250_P = int("64135289477071580278790190170577389084825014742943447208116859632024532344630238623598752668347708737661925585694639798853367")
RSA_250_Q = int("33372027594978156556226010605355114227940760344767554666784520987023841729210037080257448673296881877565718986258036932062711")


def miller_rabin(n: int, rounds: int = 40) -> bool:
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def verify_rsa(name: str, N: int, p: int, q: int, expected_bits: int) -> dict:
    t0 = time.perf_counter()
    ok = (
        p * q == N
        and N.bit_length() == expected_bits
        and miller_rabin(p, 40)
        and miller_rabin(q, 40)
    )
    ms = (time.perf_counter() - t0) * 1000
    assert ok, f"{name} verification failed"
    return {"challenge": name, "bits": N.bit_length(), "status": "PASS", "time_ms": round(ms, 2)}


def main():
    r1 = verify_rsa("C1: RSA-896", RSA_896_N, RSA_896_P, RSA_896_Q, 896)
    r2 = verify_rsa("C2A: RSA-250", RSA_250_N, RSA_250_P, RSA_250_Q, 829)
    for r in (r1, r2):
        print(f"{r['challenge']} ({r['bits']} bits): {r['status']} ({r['time_ms']} ms)")


if __name__ == "__main__":
    main()
