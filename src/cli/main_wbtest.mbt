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

///|
test "parse repeated packages, paths and a CRLF manifest in order" {
  let opts = parse_args(
    [
      "node", "cli", "--quiet", "--graph", "--gen", "out dir", "--bind", "a, b",
      "--bind", "a", "--guest", "a,b", "--guest-out", "guest", "x.mbti", "--list",
      "paths",
    ],
    fn(path) { if path == "paths" { " y.mbti\r\n\r\nz.mbti\n" } else { "" } },
  ).unwrap()
  assert_true(opts.quiet && opts.want_graph)
  assert_eq(opts.gen_dir, Some("out dir"))
  assert_eq(opts.guest_out, Some("guest"))
  assert_eq(opts.files, ["x.mbti", "y.mbti", "z.mbti"])
  assert_eq(opts.bind, ["a", "b"])
  assert_eq(opts.guest, opts.bind)
}

///|
test "missing values never consume another flag" {
  for flag in ["--gen", "--bind", "--guest", "--guest-out", "--list"] {
    assert_true(
      parse_args(["node", "cli", flag, "--quiet"], fn(_) { "" }) is Err(_),
    )
  }
  assert_true(
    parse_args(["node", "cli", "--list", "x"], fn(_) { "\r\n" }) is Err(_),
  )
  assert_true(
    parse_args(["node", "cli", "--gen", "out", "--guest", ", "], fn(_) { "" })
    is Err(_),
  )
  assert_true(
    parse_args(["node", "cli", "--bind", "a"], fn(_) { "" }) is Err(_),
  )
}
