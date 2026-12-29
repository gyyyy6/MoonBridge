"""Run after installing the wheel built from examples/mylib.mbt."""

from typing import Any, Callable, Optional

import moonbridge
from moonbridge import gyyyy6__moonbridge__mylib as my


def invalid(call: Callable[[Any], object], value: Any) -> None:
    try:
        call(value)
    except moonbridge.MoonError as error:
        assert "bad argument 1" in str(error)
    else:
        raise AssertionError(f"silently accepted {value!r}")


def main() -> None:
    host, runtime = moonbridge.install()
    try:
        assert my.add(2, 40) == 42
        assert my.greet("Python") == "Hello, Python!"
        assert my.echo_optional(None) is None
        assert my.echo_optional(0) == 0
        assert my.echo_optional_many([(None,), (0,), (42,)]) == [None, 0, 42]
        items: list[Optional[int]] = [None, 0, -7, None]
        fields: dict[str, Optional[int]] = {"empty": None, "zero": 0, "n": -7}
        assert my.echo_array(items) == items
        assert my.echo_map(fields) == fields
        assert my.echo_array_many([([],), (items,)]) == [[], items]
        assert my.echo_map_many([({},), (fields,)]) == [{}, fields]
        for wrong in ("wrong", True, 3.5):
            invalid(my.echo_optional, wrong)
            invalid(my.echo_array, [0, wrong])
            invalid(my.echo_map, {"x": wrong})
            invalid(my.echo_optional_many, [(None,), (wrong,)])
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
