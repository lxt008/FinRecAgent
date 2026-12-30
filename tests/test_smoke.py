from finrecagent import main


def test_main_prints_greeting(capsys) -> None:
    main()
    assert "Hello from finrecagent!" in capsys.readouterr().out
