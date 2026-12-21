"""Shared helpers for the EUDI Wallet integration workshop.

Everything here is local and deterministic enough to test: real ES256 (ECDSA P-256 / SHA-256),
real SD-JWT disclosure hashing (RFC 9901), real CBOR/COSE mdoc structures (ISO/IEC 18013-5 data model),
real X.509 chains and an IETF Token Status List. Demo keys are derived from fixed labels so runs are
reproducible; never reuse them outside this workshop.
"""
