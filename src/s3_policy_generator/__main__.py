"""Command-line entry point."""

from .app import S3PolicyGeneratorApp


def main() -> None:
    """Run the terminal user interface."""
    S3PolicyGeneratorApp().run()


if __name__ == "__main__":
    main()
