"""Reference SLH-DSA (FIPS 205, final) implementation in pure Python.

Written directly from FIPS 205 (August 2024): addresses (sec 4.2), WOTS+ (sec 5),
XMSS (sec 6), hypertree (sec 7), FORS (sec 8), internal functions (sec 9),
external pure/pre-hash wrappers (sec 10), SHAKE (sec 11.1) and SHA2 (sec 11.2)
instantiations, and the final parameter sets (Table 2 - note the final FORS
parameters differ from the SPHINCS+ submission: 128s is a=12, k=14, etc.).

Byte-exact validated against the NIST ACVP server vectors by
test_standards_extended_acvp.py. Reference code: clarity over speed; not
constant-time.
"""
import hashlib, hmac as _hmac

# ---- Table 2: n, h, d, h', a, k, lg_w, m -----------------------------------
_PARAMS = {
    "SLH-DSA-SHA2-128s":  ("SHA2", 16, 63, 7, 9, 12, 14, 4, 30),
    "SLH-DSA-SHAKE-128s": ("SHAKE", 16, 63, 7, 9, 12, 14, 4, 30),
    "SLH-DSA-SHA2-128f":  ("SHA2", 16, 66, 22, 3, 6, 33, 4, 34),
    "SLH-DSA-SHAKE-128f": ("SHAKE", 16, 66, 22, 3, 6, 33, 4, 34),
    "SLH-DSA-SHA2-192s":  ("SHA2", 24, 63, 7, 9, 14, 17, 4, 39),
    "SLH-DSA-SHAKE-192s": ("SHAKE", 24, 63, 7, 9, 14, 17, 4, 39),
    "SLH-DSA-SHA2-192f":  ("SHA2", 24, 66, 22, 3, 8, 33, 4, 42),
    "SLH-DSA-SHAKE-192f": ("SHAKE", 24, 66, 22, 3, 8, 33, 4, 42),
    "SLH-DSA-SHA2-256s":  ("SHA2", 32, 64, 8, 8, 14, 22, 4, 47),
    "SLH-DSA-SHAKE-256s": ("SHAKE", 32, 64, 8, 8, 14, 22, 4, 47),
    "SLH-DSA-SHA2-256f":  ("SHA2", 32, 68, 17, 4, 9, 35, 4, 49),
    "SLH-DSA-SHAKE-256f": ("SHAKE", 32, 68, 17, 4, 9, 35, 4, 49),
}
# Address types (sec 4.2)
WOTS_HASH, WOTS_PK, TREE, FORS_TREE, FORS_ROOTS, WOTS_PRF, FORS_PRF = range(7)

def _tb(x, l):  # toByte
    return x.to_bytes(l, "big")

class ADRS:
    """32-byte address, big-endian words (sec 4.2)."""
    __slots__ = ("b",)
    def __init__(self, b=b"\x00" * 32):
        self.b = bytearray(b)
    def copy(self):
        return ADRS(bytes(self.b))
    def setLayerAddress(self, l):
        self.b[0:4] = _tb(l, 4)
    def setTreeAddress(self, t):
        self.b[4:16] = _tb(t, 12)
    def setTypeAndClear(self, y):
        self.b[16:20] = _tb(y, 4)
        self.b[20:32] = b"\x00" * 12
    def setKeyPairAddress(self, i):
        self.b[20:24] = _tb(i, 4)
    def getKeyPairAddress(self):
        return int.from_bytes(self.b[20:24], "big")
    def setChainAddress(self, i):
        self.b[24:28] = _tb(i, 4)
    def setTreeHeight(self, i):
        self.b[24:28] = _tb(i, 4)
    def setHashAddress(self, i):
        self.b[28:32] = _tb(i, 4)
    def setTreeIndex(self, i):
        self.b[28:32] = _tb(i, 4)
    def getTreeIndex(self):
        return int.from_bytes(self.b[28:32], "big")
    def compressed(self):  # ADRS^c (sec 11.2): 22 bytes
        b = self.b
        return bytes(b[3:4]) + bytes(b[8:16]) + bytes(b[19:20]) + bytes(b[20:32])

def _mgf1(hashfn, seed, outlen):  # RFC 8017 B.2.1
    out = b""
    for c in range((outlen + hashfn().digest_size - 1) // hashfn().digest_size):
        out += hashfn(seed + _tb(c, 4)).digest()
    return out[:outlen]

class _Hashes:
    """The six function instantiations from sec 11.1 / 11.2."""
    def __init__(self, fam, n, m):
        self.fam, self.n, self.m = fam, n, m
        self.big = n != 16  # SHA2 security categories 3 and 5 use SHA-512 for H, T, H_msg, PRF_msg
    def hmsg(self, R, pkseed, pkroot, M):
        if self.fam == "SHAKE":
            return hashlib.shake_256(R + pkseed + pkroot + M).digest(self.m)
        if self.big:
            return _mgf1(hashlib.sha512, R + pkseed + hashlib.sha512(R + pkseed + pkroot + M).digest(), self.m)
        return _mgf1(hashlib.sha256, R + pkseed + hashlib.sha256(R + pkseed + pkroot + M).digest(), self.m)
    def prf(self, pkseed, skseed, adrs):
        if self.fam == "SHAKE":
            return hashlib.shake_256(pkseed + bytes(adrs.b) + skseed).digest(self.n)
        return hashlib.sha256(pkseed + b"\x00" * (64 - self.n) + adrs.compressed() + skseed).digest()[:self.n]
    def prf_msg(self, skprf, optrand, M):
        if self.fam == "SHAKE":
            return hashlib.shake_256(skprf + optrand + M).digest(self.n)
        h = hashlib.sha512 if self.big else hashlib.sha256
        return _hmac.new(skprf, optrand + M, h).digest()[:self.n]
    def f(self, pkseed, adrs, m1):
        if self.fam == "SHAKE":
            return hashlib.shake_256(pkseed + bytes(adrs.b) + m1).digest(self.n)
        return hashlib.sha256(pkseed + b"\x00" * (64 - self.n) + adrs.compressed() + m1).digest()[:self.n]
    def _tl(self, pkseed, adrs, ml):
        if self.fam == "SHAKE":
            return hashlib.shake_256(pkseed + bytes(adrs.b) + ml).digest(self.n)
        if self.big:
            return hashlib.sha512(pkseed + b"\x00" * (128 - self.n) + adrs.compressed() + ml).digest()[:self.n]
        return hashlib.sha256(pkseed + b"\x00" * (64 - self.n) + adrs.compressed() + ml).digest()[:self.n]
    h = _tl  # H is T_2

def _base2b(X, b, out_len):  # Algorithm 4: first out_len*b bits of X, big-endian bit order
    out = []
    pos = 0
    for _ in range(out_len):
        v = 0
        for j in range(b):
            bit = (X[(pos + j) // 8] >> (7 - (pos + j) % 8)) & 1
            v = (v << 1) | bit
        out.append(v)
        pos += b
    return out

class SLH_DSA:
    def __init__(self, name):
        fam, n, h, d, hp, a, k, lgw, m = _PARAMS[name]
        self.name, self.fam, self.n, self.h, self.d = name, fam, n, h, d
        self.hp, self.a, self.k, self.lgw, self.m = hp, a, k, lgw, m
        self.H = _Hashes(fam, n, m)
        w = 1 << lgw
        self.w = w
        len1 = (8 * n + lgw - 1) // lgw
        len2 = 0
        while (1 << (lgw * len2)) <= len1 * (w - 1):
            len2 += 1
        self.len1, self.len2, self.len = len1, len2, len1 + len2
        self.sig_bytes = (1 + k * (1 + a) + h + d * self.len) * n
        self._node_cache = {}

    # ---- WOTS+ (sec 5) ----
    def _chain(self, X, i, s, pkseed, adrs):
        tmp = X
        for j in range(i, i + s):
            adrs.setHashAddress(j)
            tmp = self.H.f(pkseed, adrs, tmp)
        return tmp

    def _wots_msg(self, M):  # shared by wots_sign / wots_pkFromSig (Algs 7/8 lines 1-7)
        lgw, w = self.lgw, self.w
        msg = _base2b(M, lgw, self.len1)
        csum = sum(w - 1 - v for v in msg)
        csum <<= (8 - ((self.len2 * lgw) % 8)) % 8
        nbytes = (self.len2 * lgw + 7) // 8
        return msg + _base2b(_tb(csum, nbytes), lgw, self.len2)

    def _wots_pkGen(self, skseed, pkseed, adrs):  # Algorithm 6
        skADRS = adrs.copy()
        skADRS.setTypeAndClear(WOTS_PRF)
        skADRS.setKeyPairAddress(adrs.getKeyPairAddress())
        tmp = []
        for i in range(self.len):
            skADRS.setChainAddress(i)
            sk = self.H.prf(pkseed, skseed, skADRS)
            adrs.setChainAddress(i)
            tmp.append(self._chain(sk, 0, self.w - 1, pkseed, adrs))
        wotspkADRS = adrs.copy()
        wotspkADRS.setTypeAndClear(WOTS_PK)
        wotspkADRS.setKeyPairAddress(adrs.getKeyPairAddress())
        return self.H._tl(pkseed, wotspkADRS, b"".join(tmp))

    def _wots_sign(self, M, skseed, pkseed, adrs):  # Algorithm 7
        msg = self._wots_msg(M)
        skADRS = adrs.copy()
        skADRS.setTypeAndClear(WOTS_PRF)
        skADRS.setKeyPairAddress(adrs.getKeyPairAddress())
        sig = []
        for i in range(self.len):
            skADRS.setChainAddress(i)
            sk = self.H.prf(pkseed, skseed, skADRS)
            adrs.setChainAddress(i)
            sig.append(self._chain(sk, 0, msg[i], pkseed, adrs))
        return b"".join(sig)

    def _wots_pkFromSig(self, sig, M, pkseed, adrs):  # Algorithm 8
        msg = self._wots_msg(M)
        n = self.n
        tmp = []
        for i in range(self.len):
            adrs.setChainAddress(i)
            tmp.append(self._chain(sig[i * n:(i + 1) * n], msg[i], self.w - 1 - msg[i], pkseed, adrs))
        wotspkADRS = adrs.copy()
        wotspkADRS.setTypeAndClear(WOTS_PK)
        wotspkADRS.setKeyPairAddress(adrs.getKeyPairAddress())
        return self.H._tl(pkseed, wotspkADRS, b"".join(tmp))

    # ---- XMSS (sec 6) ----
    def _xmss_node(self, skseed, i, z, pkseed, adrs):  # Algorithm 9
        if z == 0:
            a = adrs.copy()
            a.setTypeAndClear(WOTS_HASH)
            a.setKeyPairAddress(i)
            return self._wots_pkGen(skseed, pkseed, a)
        key = (i, z, bytes(adrs.b[0:16]))
        hit = self._node_cache.get(key)
        if hit is not None:
            return hit
        lnode = self._xmss_node(skseed, 2 * i, z - 1, pkseed, adrs)
        rnode = self._xmss_node(skseed, 2 * i + 1, z - 1, pkseed, adrs)
        a = adrs.copy()
        a.setTypeAndClear(TREE)
        a.setTreeHeight(z)
        a.setTreeIndex(i)
        node = self.H.h(pkseed, a, lnode + rnode)
        self._node_cache[key] = node
        return node

    def _xmss_sign(self, M, skseed, idx, pkseed, adrs):  # Algorithm 10
        auth = []
        for j in range(self.hp):
            k = (idx >> j) ^ 1
            auth.append(self._xmss_node(skseed, k, j, pkseed, adrs))
        a = adrs.copy()
        a.setTypeAndClear(WOTS_HASH)
        a.setKeyPairAddress(idx)
        sig = self._wots_sign(M, skseed, pkseed, a)
        return sig + b"".join(auth)

    def _xmss_pkFromSig(self, idx, sig_xmss, M, pkseed, adrs):  # Algorithm 11
        n = self.n
        sig = sig_xmss[:self.len * n]
        auth = sig_xmss[self.len * n:(self.len + self.hp) * n]
        a = adrs.copy()
        a.setTypeAndClear(WOTS_HASH)
        a.setKeyPairAddress(idx)
        node0 = self._wots_pkFromSig(sig, M, pkseed, a)
        a.setTypeAndClear(TREE)
        a.setTreeIndex(idx)
        for k in range(self.hp):
            a.setTreeHeight(k + 1)
            if (idx >> k) & 1 == 0:
                a.setTreeIndex(a.getTreeIndex() // 2)
                node0 = self.H.h(pkseed, a, node0 + auth[k * n:(k + 1) * n])
            else:
                a.setTreeIndex((a.getTreeIndex() - 1) // 2)
                node0 = self.H.h(pkseed, a, auth[k * n:(k + 1) * n] + node0)
        return node0

    # ---- Hypertree (sec 7) ----
    def _ht_sign(self, M, skseed, pkseed, idx_tree, idx_leaf):  # Algorithm 12
        adrs = ADRS()
        adrs.setTreeAddress(idx_tree)
        sig_tmp = self._xmss_sign(M, skseed, idx_leaf, pkseed, adrs)
        sig_ht = sig_tmp
        root = self._xmss_pkFromSig(idx_leaf, sig_tmp, M, pkseed, adrs)
        for j in range(1, self.d):
            idx_leaf = idx_tree % (1 << self.hp)
            idx_tree >>= self.hp
            adrs.setLayerAddress(j)
            adrs.setTreeAddress(idx_tree)
            sig_tmp = self._xmss_sign(root, skseed, idx_leaf, pkseed, adrs)
            sig_ht += sig_tmp
            if j < self.d - 1:
                root = self._xmss_pkFromSig(idx_leaf, sig_tmp, root, pkseed, adrs)
        return sig_ht

    def _ht_verify(self, M, sig_ht, pkseed, idx_tree, idx_leaf, pkroot):  # Algorithm 13
        adrs = ADRS()
        adrs.setTreeAddress(idx_tree)
        sz = (self.hp + self.len) * self.n
        node = self._xmss_pkFromSig(idx_leaf, sig_ht[:sz], M, pkseed, adrs)
        for j in range(1, self.d):
            idx_leaf = idx_tree % (1 << self.hp)
            idx_tree >>= self.hp
            adrs.setLayerAddress(j)
            adrs.setTreeAddress(idx_tree)
            node = self._xmss_pkFromSig(idx_leaf, sig_ht[j * sz:(j + 1) * sz], node, pkseed, adrs)
        return node == pkroot

    # ---- FORS (sec 8) ----
    def _fors_skGen(self, skseed, pkseed, adrs, idx):  # Algorithm 14
        skADRS = adrs.copy()
        skADRS.setTypeAndClear(FORS_PRF)
        skADRS.setKeyPairAddress(adrs.getKeyPairAddress())
        skADRS.setTreeIndex(idx)
        return self.H.prf(pkseed, skseed, skADRS)

    def _fors_node(self, skseed, i, z, pkseed, adrs):  # Algorithm 15
        if z == 0:
            sk = self._fors_skGen(skseed, pkseed, adrs, i)
            a = adrs.copy()
            a.setTreeHeight(0)
            a.setTreeIndex(i)
            return self.H.f(pkseed, a, sk)
        lnode = self._fors_node(skseed, 2 * i, z - 1, pkseed, adrs)
        rnode = self._fors_node(skseed, 2 * i + 1, z - 1, pkseed, adrs)
        a = adrs.copy()
        a.setTreeHeight(z)
        a.setTreeIndex(i)
        return self.H.h(pkseed, a, lnode + rnode)

    def _fors_sign(self, md, skseed, pkseed, adrs):  # Algorithm 16
        indices = _base2b(md, self.a, self.k)
        out = b""
        for i in range(self.k):
            out += self._fors_skGen(skseed, pkseed, adrs, i * (1 << self.a) + indices[i])
            for j in range(self.a):
                s = (indices[i] >> j) ^ 1
                out += self._fors_node(skseed, i * (1 << (self.a - j)) + s, j, pkseed, adrs)
        return out

    def _fors_pkFromSig(self, sig_fors, md, pkseed, adrs):  # Algorithm 17
        indices = _base2b(md, self.a, self.k)
        n, a = self.n, self.a
        roots = []
        for i in range(self.k):
            sk = sig_fors[(i * (a + 1)) * n:(i * (a + 1) + 1) * n]
            auth = sig_fors[(i * (a + 1) + 1) * n:(i + 1) * (a + 1) * n]
            adrs.setTreeHeight(0)
            adrs.setTreeIndex(i * (1 << a) + indices[i])
            node0 = self.H.f(pkseed, adrs, sk)
            for j in range(a):
                adrs.setTreeHeight(j + 1)
                if (indices[i] >> j) & 1 == 0:
                    adrs.setTreeIndex(adrs.getTreeIndex() // 2)
                    node0 = self.H.h(pkseed, adrs, node0 + auth[j * n:(j + 1) * n])
                else:
                    adrs.setTreeIndex((adrs.getTreeIndex() - 1) // 2)
                    node0 = self.H.h(pkseed, adrs, auth[j * n:(j + 1) * n] + node0)
            roots.append(node0)
        forspkADRS = adrs.copy()
        forspkADRS.setTypeAndClear(FORS_ROOTS)
        forspkADRS.setKeyPairAddress(adrs.getKeyPairAddress())
        return self.H._tl(pkseed, forspkADRS, b"".join(roots))

    # ---- SLH-DSA internal (sec 9) ----
    def _split_digest(self, digest):
        ka_bytes = (self.k * self.a + 7) // 8
        tree_bytes = (self.h - self.h // self.d + 7) // 8
        leaf_bytes = (self.h // self.d + 7) // 8
        md = digest[:ka_bytes]
        t1 = int.from_bytes(digest[ka_bytes:ka_bytes + tree_bytes], "big") % (1 << (self.h - self.h // self.d))
        t2 = int.from_bytes(digest[ka_bytes + tree_bytes:ka_bytes + tree_bytes + leaf_bytes], "big") % (1 << (self.h // self.d))
        return md, t1, t2

    def keygen_internal(self, skseed, skprf, pkseed):  # Algorithm 18
        self._node_cache.clear()
        adrs = ADRS()
        adrs.setLayerAddress(self.d - 1)
        pkroot = self._xmss_node(skseed, 0, self.hp, pkseed, adrs)
        sk = skseed + skprf + pkseed + pkroot
        pk = pkseed + pkroot
        return pk, sk

    def sign_internal(self, M, sk, addrnd=None):  # Algorithm 19
        self._node_cache.clear()
        n = self.n
        skseed, skprf, pkseed, pkroot = sk[:n], sk[n:2 * n], sk[2 * n:3 * n], sk[3 * n:4 * n]
        opt_rand = pkseed if addrnd is None else addrnd  # deterministic variant vs hedged
        R = self.H.prf_msg(skprf, opt_rand, M)
        digest = self.H.hmsg(R, pkseed, pkroot, M)
        md, idx_tree, idx_leaf = self._split_digest(digest)
        adrs = ADRS()
        adrs.setTreeAddress(idx_tree)
        adrs.setTypeAndClear(FORS_TREE)
        adrs.setKeyPairAddress(idx_leaf)
        sig_fors = self._fors_sign(md, skseed, pkseed, adrs)
        pk_fors = self._fors_pkFromSig(sig_fors, md, pkseed, adrs)
        sig_ht = self._ht_sign(pk_fors, skseed, pkseed, idx_tree, idx_leaf)
        return R + sig_fors + sig_ht

    def verify_internal(self, M, sig, pk):  # Algorithm 20
        n = self.n
        if len(sig) != self.sig_bytes:
            return False
        pkseed, pkroot = pk[:n], pk[n:2 * n]
        R = sig[:n]
        sig_fors = sig[n:(1 + self.k * (1 + self.a)) * n]
        sig_ht = sig[(1 + self.k * (1 + self.a)) * n:]
        digest = self.H.hmsg(R, pkseed, pkroot, M)
        md, idx_tree, idx_leaf = self._split_digest(digest)
        adrs = ADRS()
        adrs.setTreeAddress(idx_tree)
        adrs.setTypeAndClear(FORS_TREE)
        adrs.setKeyPairAddress(idx_leaf)
        pk_fors = self._fors_pkFromSig(sig_fors, md, pkseed, adrs)
        return self._ht_verify(pk_fors, sig_ht, pkseed, idx_tree, idx_leaf, pkroot)

    # ---- External wrappers (sec 10): pure and pre-hash ----
    def sign(self, M, ctx, sk, addrnd=None):
        return self.sign_internal(bytes([0, len(ctx)]) + ctx + M, sk, addrnd)

    def verify(self, M, sig, ctx, pk):
        return self.verify_internal(bytes([0, len(ctx)]) + ctx + M, sig, pk)

    def hash_sign(self, M, ctx, ph, sk, addrnd=None):
        oid, phm = _prehash(ph, M)
        return self.sign_internal(bytes([1, len(ctx)]) + ctx + oid + phm, sk, addrnd)

    def hash_verify(self, M, sig, ctx, ph, pk):
        oid, phm = _prehash(ph, M)
        return self.verify_internal(bytes([1, len(ctx)]) + ctx + oid + phm, sig, pk)

# DER OIDs and digest lengths for the approved pre-hash functions (FIPS 204/205,
# sec 5.4.1 / Alg 23; joint-iso-itu-t(2) country(16) us(840) org(1) gov(101)
# csor(3) nistAlgorithm(4) hashAlgs(2)).
_PREHASH = {
    "SHA2-224":     (0x04, lambda M: hashlib.sha224(M).digest()),
    "SHA2-256":     (0x01, lambda M: hashlib.sha256(M).digest()),
    "SHA2-384":     (0x02, lambda M: hashlib.sha384(M).digest()),
    "SHA2-512":     (0x03, lambda M: hashlib.sha512(M).digest()),
    "SHA2-512/224": (0x05, lambda M: hashlib.new("sha512_224", M).digest()),
    "SHA2-512/256": (0x06, lambda M: hashlib.new("sha512_256", M).digest()),
    "SHA3-224":     (0x07, lambda M: hashlib.sha3_224(M).digest()),
    "SHA3-256":     (0x08, lambda M: hashlib.sha3_256(M).digest()),
    "SHA3-384":     (0x09, lambda M: hashlib.sha3_384(M).digest()),
    "SHA3-512":     (0x0A, lambda M: hashlib.sha3_512(M).digest()),
    "SHAKE-128":    (0x0B, lambda M: hashlib.shake_128(M).digest(32)),
    "SHAKE-256":    (0x0C, lambda M: hashlib.shake_256(M).digest(64)),
}

def _prehash(ph, M):
    last, fn = _PREHASH[ph]
    oid = b"\x06\x09\x60\x86\x48\x01\x65\x03\x04\x02" + bytes([last])
    return oid, fn(M)

SLH_DSA_SHA2_128s = lambda: SLH_DSA("SLH-DSA-SHA2-128s")   # noqa: E731
SETS = {name: (lambda n=name: SLH_DSA(n)) for name in _PARAMS}
