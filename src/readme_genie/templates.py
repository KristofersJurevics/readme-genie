"""Template rendering and validation for readme-genie."""

from dataclasses import dataclass, field
from string import Template

VALID_LICENSES = ("MIT", "Apache-2.0", "GPL-3.0", "none")

TEMPLATES = ("minimal", "standard", "detailed")


@dataclass
class ProjectConfig:
    name: str = "my-project"
    description: str = "A small, useful open-source project."
    stack: str = "Python 3.11"
    features: list[str] = field(default_factory=lambda: ["Fast and zero-dependency", "Simple CLI interface"])
    install: str = "pip install ."
    usage: str = "my-project --help"
    license: str = "MIT"


def _format_features(features: list[str]) -> str:
    cleaned = [f.strip() for f in features if f.strip()]
    if not cleaned:
        cleaned = ["Easy to set up and run"]
    return "\n".join(f"- {item}" for item in cleaned)


def _license_section(license_name: str) -> str:
    if license_name == "none":
        return ""
    return f"\n## License\n\nDistributed under the {license_name} License. See `LICENSE` for details.\n"


def render_readme(config: ProjectConfig, template: str = "standard", *, custom_template: str | None = None) -> str:
    """Validate inputs and render a README.md string using the chosen template."""
    name = config.name.strip()
    if not name:
        raise ValueError("Project name cannot be empty.")
    if template not in TEMPLATES:
        raise ValueError(f"Unknown template '{template}'. Choose from: {', '.join(TEMPLATES)}.")
    if config.license not in VALID_LICENSES:
        raise ValueError(f"Unsupported license '{config.license}'. Choose from: {', '.join(VALID_LICENSES)}.")

    description = config.description.strip() or "No description provided."
    stack = config.stack.strip() or "Not specified"
    install = config.install.strip() or "See repository instructions."
    usage = config.usage.strip() or f"{name} --help"
    features_md = _format_features(config.features)
    license_md = _license_section(config.license)

    if custom_template is not None:
        try:
            return Template(custom_template).substitute(
                name=name, description=description, stack=stack, features=features_md,
                install=install, usage=usage, license=config.license,
            )
        except KeyError as exc:
            raise ValueError(f"Unknown template field: {exc.args[0]}") from exc

    if template == "minimal":
        return (
            f"# {name}\n\n"
            f"{description}\n\n"
            f"## Install\n\n```bash\n{install}\n```\n\n"
            f"## Usage\n\n```bash\n{usage}\n```\n"
            f"{license_md}"
        )

    if template == "standard":
        return (
            f"# {name}\n\n"
            f"{description}\n\n"
            f"**Tech Stack:** {stack}\n\n"
            f"## Features\n\n{features_md}\n\n"
            f"## Install\n\n```bash\n{install}\n```\n\n"
            f"## Usage\n\n```bash\n{usage}\n```\n"
            f"{license_md}"
        )

    # detailed template
    return (
        f"# {name}\n\n"
        f"> {description}\n\n"
        f"![Demo](docs/demo.gif) <!-- TODO: add screenshot/GIF -->\n\n"
        f"## Tech Stack\n\n- {stack}\n\n"
        f"## Features\n\n{features_md}\n\n"
        f"## Installation\n\n```bash\n{install}\n```\n\n"
        f"## Usage\n\n```bash\n{usage}\n```\n\n"
        f"## Contributing\n\nContributions are welcome! Please open an issue or pull request.\n\n"
        f"## Roadmap\n\n- [ ] Add automated CI checks\n- [ ] Publish first tagged release\n"
        f"{license_md}"
    )
