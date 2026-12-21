import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import ecosystem, oid4vp, pid, status_list  # noqa: E402


@pytest.fixture(scope="session")
def eco():
    return ecosystem.build()


@pytest.fixture
def resolver(eco):
    r = status_list.Resolver(eco.anchors("pid_providers"))
    r.statuses = [0] * 1000
    r.republish = lambda: r.publish(pid.STATUS_URI, status_list.make_token(pid.STATUS_URI, r.statuses, 2, issuer=eco.pid_issuer.key, chain_der=[eco.pid_issuer.der]))
    r.republish()
    return r


@pytest.fixture
def wallet(eco):
    w = oid4vp.Wallet(eco, eco.holder_key)
    w.add_sd_jwt(pid.issue_sd_jwt(eco))
    w.add_mdoc(pid.issue_mdoc(eco))
    return w
