import pytest
import requests
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway, PaymentGatewayError
from tests.support.fake_db import FakeDb


def test_integracion_timeout_pasarela_aborta_pedido(requests_mock):
    # Preparación
    requests_mock.post(
        "https://payments.example.com/api/v1/charges",
        exc=requests.exceptions.Timeout,
    )
    db = FakeDb(stock={"MONITOR": 4}, prices={"MONITOR": 200.0})
    pasarela_real = PaymentGateway()
    servicio = OrderService(db, pasarela_real)

    # Ejecución y Comprobaciones
    with pytest.raises(PaymentGatewayError, match="no respondió a tiempo"):
        servicio.place_order("MONITOR", 1, "tok_timeout")

    assert len(db.orders) == 0
    assert db.get_stock("MONITOR") == 4