from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_cli_a_servicio_pedido_exitoso(mocker, capsys):
    # Preparación
    db = FakeDb(stock={"LAPTOP": 5}, prices={"LAPTOP": 100.0})
    pasarela = mocker.Mock(spec=PaymentGateway)
    pasarela.charge.return_value = {"approved": True, "transaction_id": "tx_999"}

    servicio_real = OrderService(db, pasarela)
    mocker.patch("app.cli.build_service", return_value=servicio_real)
    mocker.patch("builtins.input", side_effect=["LAPTOP", "2", "tok_visa_ok"])

    # Ejecución
    exit_code = cli.main()
    salida = capsys.readouterr().out

    # Comprobaciones
    assert exit_code == 0
    assert "OK: pedido ORD-1 confirmado, total=232.0" in salida
    assert "ORD-1" in db.orders
    pasarela.charge.assert_called_once_with("tok_visa_ok", 232.0)