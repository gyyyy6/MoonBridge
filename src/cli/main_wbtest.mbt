///|
test "parse and stub-only modes need no guest" {
  assert_eq(option_error(None, [], [], None), None)
  assert_eq(option_error(Some("out"), [], [], None), None)
}

///|
test "reject generation flags in parse mode" {
  let error = Some("--bind, --guest and --guest-out require --gen")
  assert_eq(option_error(None, ["demo/lib"], [], None), error)
  assert_eq(option_error(None, [], ["demo/lib"], None), error)
  assert_eq(option_error(None, [], [], Some("guest")), error)
}

///|
test "a guest output directory requires a binding plan" {
  let dir = Some("out")
  let dest = Some("guest")
  let packages = ["demo/lib"]
  assert_eq(
    option_error(dir, packages, [], dest),
    Some("--guest-out needs --guest"),
  )
  assert_eq(option_error(dir, packages, packages, dest), None)
}
