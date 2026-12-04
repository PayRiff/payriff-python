import pytest

from payriff import Payriff


@pytest.mark.parametrize("secret_key", ["", "  ", None])
def test_secret_key_is_required(secret_key):
    with pytest.raises(ValueError, match="^secret_key is required$"):
        Payriff(secret_key)


def test_deprecated_app_key_sets_the_secret_key(server):
    with pytest.warns(DeprecationWarning, match="^app_key is deprecated; use secret_key$"):
        payriff = Payriff(app_key="legacy-key", base_url=server.url)
    server.ok("POST", "/api/v3/orders", {"orderId": "ORD-1"})

    payriff.orders.create(amount=1)

    assert server.last.headers["authorization"] == "legacy-key"


def test_timeout_must_be_positive():
    with pytest.raises(ValueError):
        Payriff("k", timeout=0)


def test_exposes_all_api_groups():
    payriff = Payriff("k")

    for group in ("orders", "payments", "cards", "transactions", "payouts", "invoices"):
        assert getattr(payriff, group) is not None