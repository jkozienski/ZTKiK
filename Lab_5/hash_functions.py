import hashlib
from abc import ABC, abstractmethod

import ascon


class HashFunction(ABC):
    name: str

    @abstractmethod
    def digest(self, message: bytes) -> bytes:
        pass


class SHA256Hash(HashFunction):
    name = "SHA-256"

    def digest(self, message: bytes) -> bytes:
        return hashlib.sha256(message).digest()


class SHA3Hash(HashFunction):
    name = "SHA3-256"

    def digest(self, message: bytes) -> bytes:
        return hashlib.sha3_256(message).digest()


class AsconHash(HashFunction):
    name = "ASCON-Hash"

    def digest(self, message: bytes) -> bytes:
        return ascon.hash(message, variant="Ascon-Hash", hashlength=32)
