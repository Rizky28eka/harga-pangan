from harga_pangan.cli import main


def test_cli_runs(capsys):
    assert main() == 0
    assert "skeleton only" in capsys.readouterr().out
