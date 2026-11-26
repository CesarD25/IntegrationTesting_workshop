import pytest
from app.order_service import OrderService, PaymentRejectedError
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_integracion_pasarela_rechazo_http_402(requests_mock):
    # Preparación
    requests_mock.post(
        "https://payments.example.com/api/v1/charges",
        status_code=402,
        json={"reason": "insufficient_funds"},
    )
    db = FakeDb(stock={"TECLADO": 10}, prices={"TECLADO": 50.0})
    pasarela_real = PaymentGateway()
    servicio = OrderService(db, pasarela_real)

    # Ejecución y Comprobaciones
    with pytest.raises(PaymentRejectedError):
        servicio.place_order("TECLADO", 1, "tok_sin_fondos")

    assert len(db.orders) == 0