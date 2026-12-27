///|
pub fn add(a : Int, b : Int) -> Int {
  a + b
}

///|
pub fn greet(name : String) -> String {
  "Hello, " + name + "!"
}

///|
pub fn echo_optional(value : Int?) -> Int? {
  value
}

///|
pub fn nonnegative(value : Int) -> Result[Int, String] {
  if value < 0 {
    Err("negative")
  } else {
    Ok(value)
  }
}
