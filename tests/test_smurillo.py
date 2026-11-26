from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_cli_maneja_stock_insuficiente_sin_cobrar(mocker, capsys):
    # Preparación
    db = FakeDb(stock={"MOUSE": 3}, prices={"MOUSE": 25.0})
    pasarela = mocker.Mock(spec=PaymentGateway)
    servicio_real = OrderService(db, pasarela)

    mocker.patch("app.cli.build_service", return_value=servicio_real)
    mocker.patch("builtins.input", side_effect=["MOUSE", "5", "tok_valido"])

    # Ejecución
    exit_code = cli.main()
    salida = capsys.readouterr().out

    # Comprobaciones
    assert exit_code == 1
    assert "ERROR: sin stock" in salida
    pasarela.charge.assert_not_called()
    assert len(db.orders) == 0