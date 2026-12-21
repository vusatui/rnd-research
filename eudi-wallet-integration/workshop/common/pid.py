"""A fictional PID (person identification data) in both mandated encodings.

Claim names follow the ARF PID Rulebook (Annex 3.01) and the amended CIR 2024/2977 tables:
SD-JWT VC uses OIDC/eKYC names (birthdate, place_of_birth, nationalities, address.*, date_of_expiry),
mdoc uses namespace "eu.europa.ec.eudi.pid.1" with its own identifiers (birth_date, place_of_birth, nationality,
resident_*, expiry_date). A verifier that accepts both must normalise to one internal vocabulary: CANON below.
"""
import random

from .ecosystem import Ecosystem
from .keys import pub_jwk
from . import mdoc, sdjwt

VCT = "urn:eudi:pid:1"
DOCTYPE = "eu.europa.ec.eudi.pid.1"
NS = "eu.europa.ec.eudi.pid.1"
STATUS_URI = "https://pid-provider.demo.example/status/1"

PERSON = {
    "family_name": "Mustermann", "given_name": "Erika", "birth_date": "1964-08-12",
    "birth_place": {"country": "DE", "locality": "Berlin"}, "nationality": ["DE"],
    "resident_address": "Heidestrasse 17, 51147 Koeln, DE", "resident_country": "DE",
    "issuing_country": "DE", "issuing_authority": "DE", "personal_administrative_number": "DEMO-4711-0815",
    "expiry_date": "2031-12-20",
}

# canonical data identifier -> (SD-JWT VC claim path, mdoc element identifier)
CANON = {
    "family_name": (("family_name",), "family_name"),
    "given_name": (("given_name",), "given_name"),
    "birth_date": (("birthdate",), "birth_date"),
    "birth_place": (("place_of_birth",), "place_of_birth"),
    "nationality": (("nationalities",), "nationality"),
    "resident_address": (("address", "formatted"), "resident_address"),
    "resident_country": (("address", "country"), "resident_country"),
    "issuing_country": (("issuing_country",), "issuing_country"),
    "issuing_authority": (("issuing_authority",), "issuing_authority"),
    "personal_administrative_number": (("personal_administrative_number",), "personal_administrative_number"),
    "expiry_date": (("date_of_expiry",), "expiry_date"),
}


def sd_claims(p=PERSON) -> dict:
    return {"family_name": p["family_name"], "given_name": p["given_name"], "birthdate": p["birth_date"],
            "place_of_birth": p["birth_place"], "nationalities": p["nationality"],
            "address": {"formatted": p["resident_address"], "country": p["resident_country"]},
            "issuing_country": p["issuing_country"], "issuing_authority": p["issuing_authority"],
            "personal_administrative_number": p["personal_administrative_number"], "date_of_expiry": p["expiry_date"]}


def sd_paths() -> set[tuple]:
    return {v[0] for v in CANON.values()}


def mdoc_elements(p=PERSON) -> dict:
    return {NS: {"family_name": p["family_name"], "given_name": p["given_name"], "birth_date": mdoc.full_date(p["birth_date"]),
                 "place_of_birth": p["birth_place"], "nationality": p["nationality"], "resident_address": p["resident_address"],
                 "resident_country": p["resident_country"], "issuing_country": p["issuing_country"],
                 "issuing_authority": p["issuing_authority"], "personal_administrative_number": p["personal_administrative_number"],
                 "expiry_date": mdoc.full_date(p["expiry_date"])}}


def issue_sd_jwt(eco: Ecosystem, *, idx: int = 7, issuer=None, holder_pub=None, rng=None, decoys=3) -> str:
    iss = issuer or eco.pid_issuer
    cred, _ = sdjwt.issue(sd_claims(), issuer=iss.key, chain_der=[iss.der], holder_jwk=pub_jwk(holder_pub or eco.holder_key.public_key()),
                          vct=VCT, iss="https://pid-provider.demo.example", sd_paths=sd_paths(), decoys=decoys,
                          status={"idx": idx, "uri": STATUS_URI}, rng=rng)
    return cred


def issue_mdoc(eco: Ecosystem, *, idx: int = 7, issuer=None, holder_pub=None, rng=None) -> dict:
    iss = issuer or eco.pid_issuer
    return mdoc.issue(DOCTYPE, mdoc_elements(), issuer=iss.key, chain_der=[iss.der],
                      device_pub=holder_pub or eco.holder_key.public_key(), status={"idx": idx, "uri": STATUS_URI}, rng=rng)


def canon_from_sd(claims: dict) -> dict:
    out = {}
    for name, (path, _) in CANON.items():
        cur = claims
        for p in path:
            cur = cur.get(p) if isinstance(cur, dict) else None
        if cur is not None:
            out[name] = cur
    return out


def canon_from_mdoc(claims: dict) -> dict:
    els = claims.get(NS, {})
    rev = {el: name for name, (_, el) in CANON.items()}
    return {rev[k]: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in els.items() if k in rev}
