//! The standalone Wasm test runner cannot supply the host callback import.
//! Exercise the dispatcher here on JS and in the installed Wasm wheel on Python.

///|
#cfg(target="js")
test "optional arguments distinguish missing, null, zero and mistyped values" {
  assert_eq(dec_opt_int(None), Some(None))
  assert_eq(dec_opt_int(Some(@abi.Null)), Some(None))
  assert_eq(dec_opt_int(Some(@abi.Int(0))), Some(Some(0)))
  assert_eq(dec_opt_int(Some(@abi.Bool(false))), None)
  assert_eq(dec_opt_int(Some(@abi.Str("0"))), None)
  assert_eq(dec_opt_int(Some(@abi.Double(3.5))), None)
  assert_eq(dec_opt_bool(Some(@abi.Bool(false))), Some(Some(false)))
  assert_eq(dec_opt_bool(Some(@abi.Int(0))), None)
  assert_eq(dec_opt_str(Some(@abi.Str(""))), Some(Some("")))
  assert_eq(dec_opt_str(Some(@abi.Int(0))), None)
}

///|
#cfg(target="js")
test "container decoders reject a released object after its slot is reused" {
  let before = live_handles()
  let first = enc_json_Json(Some(@json.parse("1")))
  let id = first.as_handle().unwrap()
  let items = Some(@abi.List([first]))
  let fields = Some(@abi.Map([(@abi.Str("key"), first)]))
  assert_true(dec_arr_json_Json(items) is Some(_))
  assert_true(dec_map_str_json_Json(fields) is Some(_))
  assert_eq(live_handles(), before + 1)
  assert_true(tables.json_Json.release(id))
  let second = enc_json_Json(Some(@json.parse("2")))
  assert_true(dec_json_Json(Some(first)) is None)
  assert_true(dec_arr_json_Json(items) is None)
  assert_true(dec_map_str_json_Json(fields) is None)
  assert_true(dec_json_Json(Some(second)) is Some(_))
  assert_true(tables.json_Json.release(second.as_handle().unwrap()))
  assert_eq(live_handles(), before)
}

///|
#cfg(target="js")
test "malformed release frames fail without changing the handle count" {
  let before = live_handles()
  assert_true(release_pairs([@abi.Null]) is @abi.Failed(_))
  assert_true(release_pairs([@abi.List([])]) is @abi.Failed(_))
  assert_true(
    release_pairs([@abi.List([@abi.Null, @abi.Int(1)])]) is @abi.Failed(_),
  )
  assert_true(
    release_pairs([@abi.List([@abi.Int(1), @abi.Null])]) is @abi.Failed(_),
  )
  assert_true(
    release_pairs([@abi.List([@abi.Int(-1), @abi.Int(1)])])
    is @abi.Ok(@abi.Int(0)),
  )
  assert_eq(live_handles(), before)
}

///|
#cfg(target="js")
test "the dispatcher reports typed JSON errors and rejects malformed arguments" {
  let parse = "moonbitlang/core/json::parse"
  assert_true(dispatch(parse, b"") is @abi.Failed(_))
  assert_true(dispatch(parse, @abi.encode(@abi.List([]))) is @abi.Failed(_))
  let bad_depth = @abi.List([@abi.Str("0"), @abi.Bool(true)])
  assert_true(dispatch(parse, @abi.encode(bad_depth)) is @abi.Failed(_))
  assert_true(
    dispatch(parse, @abi.encode(@abi.Str("{oops")))
    is @abi.FailedAs("moonbitlang/core/json::ParseError", _),
  )
  let before = live_handles()
  let result = dispatch(parse, @abi.encode(@abi.Str("42")))
  guard result is @abi.Ok(handle) else { fail("expected a successful parse") }
  let text = dispatch(
    "moonbitlang/core/json::Json::stringify",
    @abi.encode(handle),
  )
  assert_true(text is @abi.Ok(@abi.Str("42")))
  assert_true(tables.json_Json.release(handle.as_handle().unwrap()))
  assert_eq(live_handles(), before)
}
