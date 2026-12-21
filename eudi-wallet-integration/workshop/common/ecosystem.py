"""A tiny, fully local EUDI-like trust ecosystem used by every lab.

Roles (names are fictional, keys are derived from labels, so every run produces the same certificates):
  * PID Provider trust anchor + PID Provider signing certificate (what a Member State's trusted list / LoTE points to)
  * a rogue issuer that is NOT on any list (to show "untrusted issuer")
  * a Wallet-Relying-Party Access Certificate (WRPAC) provider CA + the verifier's access certificate
  * a national registrar that signs a (simplified) registration certificate listing the RP's intended use
  * a holder device key (stands in for a WSCD-protected key) and an attacker key

The lists are plain JSON-like dicts here. Real ecosystems publish ETSI TS 119 612 Trusted Lists and ETSI TS 119 602
Lists of Trusted Entities (LoTE); the ARF v3.0.0 requires wallets, RPs and issuers to support both.
"""
from dataclasses import dataclass, field
from functools import lru_cache

from cryptography import x509

from .keys import derive_key
from .pki import Issued, make_cert


@dataclass
class Ecosystem:
    pid_ta: Issued
    pid_issuer: Issued
    rogue_ta: Issued
    rogue_issuer: Issued
    wrpac_ca: Issued
    rp_access: Issued
    registrar_ta: Issued
    registrar: Issued
    holder_key: object
    attacker_key: object
    verifier_dns: str = "verifier.demo-bank.example"
    trusted_lists: dict = field(default_factory=dict)

    def anchors(self, list_name: str) -> list[x509.Certificate]:
        return self.trusted_lists[list_name]


@lru_cache(maxsize=1)
def build() -> Ecosystem:
    pid_ta = make_cert("Demo PID Provider Trust Anchor", derive_key("pid-ta"), None, org="Demo Member State", country="DE", ca=True)
    pid_issuer = make_cert("Demo PID Provider DS 01", derive_key("pid-issuer"), pid_ta, org="Demo Member State", country="DE", ca=False)
    rogue_ta = make_cert("Totally Legit ID Root", derive_key("rogue-ta"), None, org="Rogue Ltd", country="XX", ca=True)
    rogue_issuer = make_cert("Totally Legit PID Issuer", derive_key("rogue-issuer"), rogue_ta, org="Rogue Ltd", country="XX", ca=False)
    wrpac_ca = make_cert("Demo WRPAC Provider CA", derive_key("wrpac-ca"), None, org="Demo Access CA", country="DE", ca=True)
    rp_access = make_cert("Demo Bank AG verifier", derive_key("rp-access"), wrpac_ca, org="Demo Bank AG", country="DE", ca=False,
                          san_dns="verifier.demo-bank.example")
    registrar_ta = make_cert("Demo National Registrar Root", derive_key("registrar-ta"), None, org="Demo Registrar", country="DE", ca=True)
    registrar = make_cert("Demo National Registrar Signer", derive_key("registrar"), registrar_ta, org="Demo Registrar", country="DE", ca=False)
    eco = Ecosystem(pid_ta, pid_issuer, rogue_ta, rogue_issuer, wrpac_ca, rp_access, registrar_ta, registrar,
                    holder_key=derive_key("holder-device-key"), attacker_key=derive_key("attacker-key"))
    eco.trusted_lists = {
        "pid_providers": [pid_ta.cert],      # what a verifier trusts for PIDs (LoTE of PID Providers)
        "wrpac_providers": [wrpac_ca.cert],  # what a wallet trusts for RP access certificates
        "registrars": [registrar_ta.cert],   # what a wallet trusts for registration certificates
    }
    return eco
