# moonbitlang/core — upstream files kept for redistribution compliance

These files are **verbatim copies** of files published with the MoonBit Core
standard library, not project source:

| File | Upstream path | Purpose |
| --- | --- | --- |
| `LICENSE` | `LICENSE` | Apache-2.0 text of the upstream module |
| `NOTICE` | `NOTICE` | Upstream attribution plus third-party terms (fdlibm, V8, Go, musl, FreeBSD, Arm, Rich Felker, Orson Peters) |

## Why they are here

`moonbridge/_guest.wasm` is a WebAssembly build of `src/guest_gen/guest.mbt`.
The MoonBit compiler links the standard library packages that the guest calls
(`json`, `builtin`, `lexbuf`) into that binary, so every wheel redistributes
compiled `moonbitlang/core` code. Apache-2.0 §4 requires a recipient of a
derivative work to receive a copy of the License, and the third-party terms in
the upstream `NOTICE` require their notices to be reproduced in binary
redistributions. Keeping the upstream files in the repository is what lets
`scripts/wheel.sh` ship them inside `moonbridge-<version>.dist-info/licenses/`
without anyone re-typing or paraphrasing a license.

## Pinned upstream version

```
name = "moonbitlang/core"
version = "1.0.0-rc3+59b6157b9"
license = "Apache-2.0"
repository = "https://github.com/moonbitlang/core"
```

The copy was taken from the toolchain that builds the committed guest
(`moonc 1.0.0-rc3`, moon `0.1.20261218`), from `$MOON_HOME/lib/core`. When the
toolchain is bumped, refresh these two files from the new `lib/core` and update
the version above and in `NOTICE`; `scripts/wheel.sh` copies the files it finds
here, and the wheel smoke test fails if they stop reaching the wheel.

## Licensing of these files

They are upstream artifacts, listed under the `third_party/moonbitlang-core/**`
override annotation in `REUSE.toml`. They are not relicensed by this project:
the Apache-2.0 text is Apache's, and the notices belong to their authors.
