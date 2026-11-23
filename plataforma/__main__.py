"""python -m plataforma runs the command line."""

if __package__:
    from .cli import main
else:
    from cli import main

if __name__ == "__main__":
    raise SystemExit(main())
