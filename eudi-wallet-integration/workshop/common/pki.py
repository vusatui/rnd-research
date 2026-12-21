"""X.509 helpers: demo CA/leaf certificates, path validation, CRLs and the HAIP x509_hash value."""
from dataclasses import dataclass
from datetime import datetime, timezone

from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from .b64 import b64u, sha256
from .errors import VerificationError

NB = datetime(2026, 1, 1, tzinfo=timezone.utc)
NA = datetime(2029, 1, 1, tzinfo=timezone.utc)


@dataclass
class Issued:
    key: ec.EllipticCurvePrivateKey
    cert: x509.Certificate

    @property
    def der(self) -> bytes:
        return self.cert.public_bytes(serialization.Encoding.DER)


def _name(cn: str, org: str, country: str) -> x509.Name:
    return x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, country),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, org),
        x509.NameAttribute(NameOID.COMMON_NAME, cn),
    ])


def make_cert(cn: str, key, issuer: "Issued | None", *, org: str, country: str = "EU", ca: bool,
              san_dns: str | None = None, not_before=NB, not_after=NA, serial: int | None = None) -> Issued:
    subject = _name(cn, org, country)
    issuer_name = issuer.cert.subject if issuer else subject
    signer = issuer.key if issuer else key
    b = (x509.CertificateBuilder()
         .subject_name(subject).issuer_name(issuer_name).public_key(key.public_key())
         .serial_number(serial or int.from_bytes(sha256(cn.encode())[:8], "big"))
         .not_valid_before(not_before).not_valid_after(not_after)
         .add_extension(x509.BasicConstraints(ca=ca, path_length=0 if ca and issuer else None), critical=True)
         .add_extension(x509.KeyUsage(digital_signature=not ca, content_commitment=False, key_encipherment=False,
                                      data_encipherment=False, key_agreement=False, key_cert_sign=ca, crl_sign=ca,
                                      encipher_only=False, decipher_only=False), critical=True)
         .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False))
    if issuer:
        b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer.key.public_key()), critical=False)
    if san_dns:
        b = b.add_extension(x509.SubjectAlternativeName([x509.DNSName(san_dns)]), critical=False)
    return Issued(key, b.sign(signer, hashes.SHA256()))


def der(cert: x509.Certificate) -> bytes:
    return cert.public_bytes(serialization.Encoding.DER)


def x509_hash(cert: x509.Certificate) -> str:
    """OpenID4VP 1.0 client identifier prefix x509_hash: base64url SHA-256 of the leaf DER."""
    return b64u(sha256(der(cert)))


def fingerprint(cert: x509.Certificate) -> str:
    return sha256(der(cert)).hex()


def make_crl(ca: Issued, revoked_serials: list[int], at: datetime) -> x509.CertificateRevocationList:
    b = x509.CertificateRevocationListBuilder().issuer_name(ca.cert.subject).last_update(at).next_update(NA)
    for s in revoked_serials:
        b = b.add_revoked_certificate(x509.RevokedCertificateBuilder().serial_number(s).revocation_date(at).build())
    return b.sign(ca.key, hashes.SHA256())


def _verify_sig(child: x509.Certificate, parent: x509.Certificate) -> bool:
    try:
        parent.public_key().verify(child.signature, child.tbs_certificate_bytes, ec.ECDSA(child.signature_hash_algorithm))
        return True
    except InvalidSignature:
        return False


def validate_chain(chain: list[x509.Certificate], anchors: list[x509.Certificate], at: datetime,
                   crls: list[x509.CertificateRevocationList] | None = None) -> x509.Certificate:
    """Validate leaf-first chain (trust anchor NOT included, as HAIP requires) up to one of anchors.

    Checks: validity windows, issuer/subject linkage, signatures, CA basic constraints on issuers,
    digitalSignature on the leaf, no self-signed leaf, optional CRLs. Returns the matching anchor.
    """
    if not chain:
        raise VerificationError("untrusted_issuer: empty certificate chain")
    leaf = chain[0]
    if leaf.issuer == leaf.subject and _verify_sig(leaf, leaf):
        raise VerificationError("untrusted_issuer: self-signed leaf certificate")
    if not leaf.extensions.get_extension_for_class(x509.KeyUsage).value.digital_signature:
        raise VerificationError("bad_certificate: leaf lacks digitalSignature key usage")
    for c in chain:
        if not (c.not_valid_before_utc <= at <= c.not_valid_after_utc):
            raise VerificationError(f"expired_certificate: {c.subject.rfc4514_string()} not valid at {at.isoformat()}")
    for child, parent in zip(chain, chain[1:]):
        if child.issuer != parent.subject or not _verify_sig(child, parent):
            raise VerificationError("bad_chain: broken issuer/signature link")
        if not parent.extensions.get_extension_for_class(x509.BasicConstraints).value.ca:
            raise VerificationError("bad_chain: intermediate is not a CA")
    top = chain[-1]
    for anchor in anchors:
        if top.issuer == anchor.subject and _verify_sig(top, anchor):
            for crl in crls or []:
                if crl.issuer == anchor.subject or any(crl.issuer == c.subject for c in chain[1:]):
                    for c in chain:
                        if crl.get_revoked_certificate_by_serial_number(c.serial_number) is not None and crl.issuer == c.issuer:
                            raise VerificationError(f"revoked_certificate: serial {c.serial_number} is on the CRL of {crl.issuer.rfc4514_string()}")
            return anchor
    raise VerificationError("untrusted_issuer: chain does not end at a trust anchor on the trusted list")
