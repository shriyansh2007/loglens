from loglens.cli import main


def test_cli_with_valid_log_file(tmp_path, monkeypatch, capsys):
    log_file = tmp_path / "sample.log"

    log_file.write_text(
        "2026-12-29 10:00:00 INFO Started\n"
        "2026-12-29 10:05:00 ERROR Database failed\n",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        "sys.argv",
        ["loglens", str(log_file)]
    )

    main()

    output = capsys.readouterr().out

    assert "Database failed" in output
    assert "Investigation Timeline:" in output


def test_cli_with_missing_file(monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        ["loglens", "missing.log"]
    )

    main()

    output = capsys.readouterr().out

    assert "Log file not found." in output


def test_cli_help(monkeypatch):
    import pytest

    monkeypatch.setattr(
        "sys.argv",
        ["loglens", "--help"]
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 0