"""Preview renders real templates without writing or overwriting output files."""

import pytest
from readme_genie.cli import main


@pytest.mark.parametrize("template", ["minimal", "standard", "detailed"])
def test_preview_matches_written_template_and_creates_no_output(tmp_path, template):
    written = tmp_path / "expected.md"
    assert main(["--yes", "--name", "Demo", "--template", template, "--output", str(written)], print_fn=lambda _: None) == 0
    expected = written.read_text()
    output = tmp_path / "absent" / "README.md"
    lines = []
    assert main(["--yes", "--name", "Demo", "--template", template, "--output", str(output), "--preview"], print_fn=lines.append) == 0
    assert lines == [expected]
    assert not output.parent.exists()


@pytest.mark.parametrize("force", [[], ["--force"]])
def test_preview_never_overwrites_existing_file(tmp_path, force, capsys):
    existing = tmp_path / "README.md"
    existing.write_text("Keep this content")
    assert main(["--yes", "--name", "Demo", "--output", str(existing), "--preview", *force]) == 0
    assert existing.read_text() == "Keep this content"
    output = capsys.readouterr().out
    assert output.startswith("# Demo") and "Generated " not in output


def test_interactive_preview_uses_prompts_without_writing_default(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    lines = []
    assert main(["--name", "Demo", "--preview"], input_fn=lambda _: "", print_fn=lines.append) == 0
    assert lines[0].startswith("# Demo")
    assert not (tmp_path / "README.md").exists()


def test_custom_template_preview_and_missing_template_error(tmp_path, capsys):
    template = tmp_path / "custom.md"
    template.write_text("# $name\n$description\n")
    lines = []
    assert main(["--yes", "--name", "Demo", "--template-file", str(template), "--preview"], print_fn=lines.append) == 0
    assert lines[0].startswith("# Demo")
    assert main(["--yes", "--template-file", str(tmp_path / "missing.md"), "--preview"]) == 2
    assert "Error:" in capsys.readouterr().err
