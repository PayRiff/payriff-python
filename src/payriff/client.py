from __future__ import annotations

import warnings

from ._transport import Transport
from .models import Region
from .resources import CardsApi, InvoicesApi, OrdersApi, PaymentsApi, PayoutsApi, TransactionsApi


class Payriff:
    def __init__(
        self,
        secret_key: str | None = None,
        *,
        merchant_id: str | None = None,
        timeout: float = 60.0,
        region: Region = Region.AZERBAIJAN,
        base_url: str | None = None,
        app_key: str | None = None,
    ):
        if app_key is not None:
            warnings.warn("app_key is deprecated; use secret_key", DeprecationWarning, stacklevel=2)
            if secret_key is None:
                secret_key = app_key
        if not isinstance(secret_key, str) or not secret_key.strip():
            raise ValueError("secret_key is required")
        if timeout <= 0:
            raise ValueError("timeout must be a positive number of seconds")
        region = Region(region)
        transport = Transport(base_url or region.base_url, secret_key, merchant_id, timeout)
        self.orders = OrdersApi(transport, region.currency)
        self.payments = PaymentsApi(transport, region.currency)
        self.cards = CardsApi(transport)
        self.transactions = TransactionsApi(transport)
        self.payouts = PayoutsApi(transport)
        self.invoices = InvoicesApi(transport, region.currency)