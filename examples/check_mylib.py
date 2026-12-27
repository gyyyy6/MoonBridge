"""Run after installing the wheel built from examples/mylib.mbt."""

import moonbridge
from moonbridge import gyyyy6__moonbridge__mylib as my


def main() -> None:
    host, runtime = moonbridge.install()
    try:
        assert my.add(2, 40) == 42
        assert my.greet("Python") == "Hello, Python!"
        assert my.echo_optional(None) is None
        assert my.echo_optional(0) == 0
        assert my.echo_optional_many([(None,), (0,), (42,)]) == [None, 0, 42]
        assert my.nonnegative(42) == 42
        try:
            my.nonnegative(-1)
        except moonbridge.MoonError as error:
            assert "negative" in str(error)
        else:
            raise AssertionError("expected Result.Err to raise MoonError")
        assert host.live_handles() == 0
        print("Custom wheel passed: add, greet, Option, batch, Result")
    finally:
        runtime.close()
        host.close()


if __name__ == "__main__":
    main()
