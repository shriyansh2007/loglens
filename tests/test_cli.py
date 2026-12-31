from loglens.cli import main


def test_cli_with_custom_window(tmp_path, monkeypatch, capsys):
    log_file = tmp_path / "custom.log"

    log_file.write_text(
        "2026-12-29 09:50:00 INFO Early event\n"
        "2026-12-29 10:00:00 ERROR Database failed\n"
        "2026-12-29 10:08:00 INFO Later event\n",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        "sys.argv",
        ["loglens", str(log_file), "--window", "10"]
    )

    from loglens.cli import main
    main()

    output = capsys.readouterr().out

    assert "Early event" in output
    assert "Later event" in output


def test_cli_with_zero_window(tmp_path, monkeypatch, capsys):
    log_file = tmp_path / "zero.log"

    log_file.write_text(
        "2026-12-29 09:59:00 INFO Before error\n"
        "2026-12-29 10:00:00 ERROR Database failed\n"
        "2026-12-29 10:01:00 INFO After error\n",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        "sys.argv",
        ["loglens", str(log_file), "--window", "0"]
    )

    from loglens.cli import main
    main()

    output = capsys.readouterr().out

    assert "Database failed" in output
    assert "Before error" not in output
    assert "After error" not in output


def test_cli_rejects_negative_window(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["loglens", "sample.log", "--window", "-5"]
    )

    import pytest

    from loglens.cli import main

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 2

    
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