import pytest

from payriff import Region


def test_regions_map_to_base_url_and_currency():
    assert (Region.AZERBAIJAN.base_url, Region.AZERBAIJAN.currency) == ("https://api.payriff.com", "AZN")
    assert (Region.KSA.base_url, Region.KSA.currency) == ("https://api.gccpay.sa", "SAR")
    assert Region("ksa") is Region.KSA


@pytest.mark.parametrize("deprecated", [Region.SAUDI, "saudi"])
def test_deprecated_saudi_keeps_its_value_and_uses_the_ksa_api(deprecated):
    region = Region(deprecated)

    assert (region, region.value) == (Region.SAUDI, "saudi")
    assert (region.base_url, region.currency) == ("https://api.gccpay.sa", "SAR")


def test_ksa_defaults_to_sar(server):
    payriff = server.client(region=Region.KSA)

    server.ok("POST", "/api/v3/orders", {"orderId": "ORD-1"})
    payriff.orders.create(amount=1)
    assert server.last.json()["currency"] == "SAR"

    server.ok("POST", "/api/v3/autoPay", {"orderId": "ORD-2"})
    payriff.payments.auto_pay(card_uuid="card-1", amount=1, description="x")
    assert server.last.json()["currency"] == "SAR"

    server.ok("POST", "/api/v2/invoices", {"invoiceUuid": "inv-1"})
    payriff.invoices.create(amount=1)
    assert server.last.json()["body"]["currencyType"] == "SAR"


def test_explicit_currency_wins_over_region(server):
    server.ok("POST", "/api/v3/orders", {"orderId": "ORD-1"})

    server.client(region=Region.KSA).orders.create(amount=1, currency="USD")

    assert server.last.json()["currency"] == "USD"