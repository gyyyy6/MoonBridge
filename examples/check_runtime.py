"""Exercise ownership, exceptions and user-facing types on an installed wheel."""

from typing import Callable

import moonbridge
from moonbridge import gyyyy6__moonbridge__callbacks as cb
from moonbridge import moonbitlang__core__json as j


def rejected(call: Callable[[], object]) -> None:
    try:
        call()
    except moonbridge.MoonStateError:
        return
    raise AssertionError("expected MoonStateError before crossing into the guest")


def main() -> None:
    host_a, a = moonbridge.install()
    try:
        with j.parse("1") as first, cb.Cursor(1, "a") as cursor_a:
            host_b, b = moonbridge.install()
            try:
                with j.parse("2") as second, cb.Cursor(2, "b") as cursor_b:
                    assert first.handle_id == second.handle_id
                    assert first.stringify() == "1"
                    assert second.stringify() == "2"
                    cursor_a.pos = 42
                    assert (cursor_a.pos, cursor_b.pos) == (42, 2)
                    before = a.crossings, b.crossings
                    rejected(lambda: first.equal(second))
                    rejected(lambda: j.Json.array([first]))
                    rejected(lambda: j.Json.object_({"foreign": first}))
                    rejected(lambda: b.request_many(
                        "moonbitlang/core/json::Json::stringify",
                        [(second, None, None, None), (first, None, None, None)],
                    ))
                    assert (a.crossings, b.crossings) == before
                    moonbridge.set_default(a)
                    assert second.stringify() == "2"
                    with j.null as one, j.null as two:
                        assert one.handle_id != two.handle_id
                        assert one.stringify() == "null" and one.equal(two)
                    rejected(one.stringify)
                    rejected(lambda: first.equal(one))
                assert host_b.live_handles() == 0
            finally:
                b.close()
                host_b.close()
        try:
            j.parse("{oops")
        except j.ParseError as exc:
            assert exc.to_string() == str(exc) and exc.message
        else:
            raise AssertionError("expected a typed parse failure")
        assert host_a.live_handles() == 0
        a.close()
        rejected(lambda: j.parse("3"))
        rejected(lambda: j.valid_many([]))
    finally:
        a.close()
        host_a.close()
    print("Runtime checks passed")


if __name__ == "__main__":
    main()
