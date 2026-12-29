///|
test "a scalar-only guest implements release and batch without handle tables" {
  let pkg = @mbti.parse(
    "package \"acme/demo\"\n\npub fn add(Int, Int) -> Int\n",
  )
  let plan = @gen.Plan::build(@map.World::build([pkg]), [pkg], [pkg.name])
  let guest = @gen.render_guest(plan)
  assert_true(has_bind(guest, "acme/demo::add"))
  assert_true(has_bind(guest, "fn release_pairs("))
  assert_true(has_bind(guest, "Some(items) => release_pairs(items)"))
  assert_true(has_bind(guest, "mb_call_batch"))
  assert_false(has_bind(guest, "tables."))
  let manifest = @gen.render_guest_pkg(plan, "gyyyy6/moonbridge/abi")
  assert_true(has_bind(manifest, "acme/demo"))
  assert_false(has_bind(manifest, "moonbitlang/core/ref"))
}

///|
test "optional positional parameters retain a single integer decoder" {
  let pkg = @mbti.parse(
    "package \"acme/demo\"\n\npub fn echo(Int?) -> Int?\n\npub fn id(Int) -> Int\n",
  )
  let plan = @gen.Plan::build(@map.World::build([pkg]), [pkg], [pkg.name])
  let guest = @gen.render_guest(plan)
  assert_eq(guest.split("fn dec_int(").count(), 2)
  assert_true(has_bind(guest, "@demo.echo(a0)"))
  assert_false(has_bind(guest, "@demo.echo(~"))
}

///|
test "a guest with objects has release routing and callback bindings" {
  let plan = standard_plan()
  let guest = @gen.render_guest(plan)
  assert_true(has_bind(guest, "tables."))
  assert_true(has_bind(guest, ".release(id)"))
  assert_true(has_bind(guest, "acme/json::takes_closure"))
  assert_true(has_bind(guest, "pub fn cb_buffer("))
  let manifest = @gen.render_guest_pkg(plan, "gyyyy6/moonbridge/abi")
  assert_true(has_bind(manifest, "moonbitlang/core/ref"))
  assert_true(has_bind(manifest, "export-memory-name"))
}

///|
test "a nullable element distinguishes absence from a malformed payload" {
  let pkg = @mbti.parse(
    "package \"acme/demo\"\n\npub fn echo(Array[Int?], Map[String, Int?]) -> Int?\n",
  )
  let plan = @gen.Plan::build(@map.World::build([pkg]), [pkg], [pkg.name])
  let guest = @gen.render_guest(plan)
  assert_eq(guest.split("fn dec_opt_int(").count(), 2)
  assert_true(has_bind(guest, "None | Some(@abi.Null) => Some(None)"))
  assert_true(has_bind(guest, "dec_opt_int(Some(item))"))
  assert_true(has_bind(guest, "dec_opt_int(Some(raw_value))"))
}
