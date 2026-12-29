# Changelog

本项目的开发按阶段推进（S0–S7），每个阶段有独立报告（`docs/`）与可复现命令。
版本号遵循 mooncakes 发布版本；日期为提交日期。

## [0.1.7] — 2026-12-29

- 实例方法、字段和返回的句柄沿用对象所属的运行时。混用运行时、访问已关闭的对象和调用已关闭的运行时会抛出 `MoonStateError`。批量调用在执行前校验全部参数。
- `Array[Int?]` 和 `Map[String, Int?]` 可编译、安装和批量往返。非法类型触发参数错误，合法的 `None` 和零值分别保留。
- `with` 保留具体类型，`j.null` 按需构造，`ParseError.to_string()` 返回异常消息。可调用模块的存根移除了缺少实现的常量和异常实例方法。
- 命令行拒绝空的包名列表和缺值选项。新增 [运行时回归](examples/check_runtime.py)、[单文件回归](examples/check_mylib.py)、guest 白盒测试、覆盖率报告以及 Linux、macOS、Windows 安装检查。
- Windows、moonc `1.0.0-rc3`、Python 3.13 下，Wasm 188 项、JS 192 项和 5 组 CLI 集成测试通过。全量构建两次得到相同的 wheel，SHA-256 为 `30339170408f6b66ec2d731afe1aa0368bff54fd40a0b3a1a486445c547ba6f3`。上版交付物见 [v0.1.6](https://github.com/gyyyy6/MoonBridge/tree/v0.1.6)。

## [0.1.6] — 2026-12-27

- 升级至 moonc `1.0.0-rc3+59b6157b9`，按同版 core 重新生成 guest 和全量 wheel，更新上游 NOTICE。新增 CLI 参数、退出码、写入失败和 guest 生成测试。

- 新增 [单文件构建示例](docs/usage-guide.md#31-从单文件生成-wheel)。独立编译 `examples/mylib.mbt` 并安装自定义 wheel，覆盖加法、字符串、位置参数 `Int?`、批量调用和 `Result[Int, String]` 的成功与失败分支。
- 修复无句柄表时缺失 `release_pairs`，区分可空位置参数与可省略的标签参数。批量函数签名写入 `.pyi`，绑定计划过滤不可用的构造器和字段。CLI 遇到空清单、缺失接口或写入失败会报告错误。
- `dist/` 下仅保留 v0.1.6 发行包。v0.1.5 原件见 [旧标签](https://github.com/gyyyy6/MoonBridge/tree/v0.1.5)。重建包和单文件包分别放进 `dist/rebuilt/` 和 `dist/custom/`。构建前核对上游文本，打包后比对四份原件并核对 RECORD 中的哈希和大小。CI 增加随包 wheel 和自定义 wheel 的安装检查。
- Windows、moonc 1.0.0-rc3、Python 3.13、wasmtime 50.0.1 下，Wasm 与 JS 各 183 项测试通过。591 份接口共 19,550 条声明全部解析成功。加入 callbacks 后有 584 份存根，`mypy --strict` 检查 588 个文件无报错。六组各 10 万次调用结束时 `live=0`、`dropped=0`。
- 两次全量重建得到相同的 wheel。SHA-256 为 `ef2cc5f66e7888ef5769855b01b7c15849631711e45452fb2bda3b4410319c65`。

## [0.1.5] — 2026-12-14

修复黑客松报名初审驳回的再分发合规问题：wheel 内含 MoonBit 标准库编译产物，
但包内没有许可证副本，仓库也没有上游归属声明。

- 驳回原文：“`moonbridge/guest.wasm` 包含标准库实现，但包内没有许可证副本，提交中也没有
  上传 NOTICE 的适用归属声明。根目录自身项目许可证不能替代缺失的上游归属。”
- 事实确认：`moonbridge/_guest.wasm` 由 `moon build --target wasm --release` 从
  `src/guest_gen/guest.mbt` 产出，编译器把 `moonbitlang/core` 的 `json` / `builtin` /
  `lexbuf` 链入二进制，属于 Apache-2.0 目标码再分发；上游 `NOTICE` 还含
  fdlibm / V8 / Go / musl / FreeBSD / Arm / Rich Felker / Orson Peters 的第三方条款。
- 新增根 [`NOTICE`](NOTICE)：本项目版权 + 上游组件清单（`moonbitlang/core`
  `1.0.0-rc2+ca74ebe6d`、来源、许可）+ 再分发方式说明。
- 新增 `third_party/moonbitlang-core/{LICENSE,NOTICE,README.md}`：上游原件逐字副本
  （取自构建 guest 的同一条工具链 `$MOON_HOME/lib/core`），`REUSE.toml` 增加
  `third_party/moonbitlang-core/**` 的 override 标注。
- 打包后端 `pack/moonbridge_build.py` 新增 `licenses/` 支持，把文本写入
  `<dist>.dist-info/licenses/`；`METADATA` 增加 `License: Apache-2.0` 与
  `License :: OSI Approved :: Apache Software License` 分类器。
- `scripts/wheel.sh` 暂存 4 个许可证文件并在安装前校验；新增
  `scripts/check_wheel_licenses.py` 作为统一门禁（CI 的 REUSE job 对
  `dist/` 里提交的 wheel 也跑一次）；`scripts/wheel_smoke.py` 增加 5 项安装后断言。
- 文档：README 增加“wheel 里的再分发归属”一节，说明四个文件与上游版本。

## [0.1.4] — 2026-12-14

修复 CI：MoonBit job 在 moonc `1.0.0-rc2` 下 `moon check --deny-warn` 失败。

- 根因：rc2（moon `0.1.20261207`）从 `moonbitlang/core/builtin` 的发布接口中移除了实验性
  SIMD 方法 `V128::equal` / `V128::to_string`。仓库里的 guest 仍按 rc1 接口生成，CI 装 `latest`
  编译时对这两处调用报 `alert_experimental`，`--deny-warn` 直接判错（2 个 error，11 秒失败）。
- 用 rc2 core 语料（144 个接口文件 / 4,464 条声明）重新生成 `src/guest_gen/guest.mbt`，
  不手改生成物；全语料 566 文件 / 19,283 条声明解析 100%。
- `src/gen/symbols.mbt` 新增规划规则：实验性 builtin SIMD 类型（`V128`）上的方法按
  `experimental-receiver` 跳过，`.pyi` 随同一份计划过滤。这样即使该方法将来重新出现在接口里，
  也不会再生成一个 `--deny-warn` 编译不过的调用；回归测试 +1。
- 验证：`check / test / fmt --deny-warn`、wasm + js 双目标、`moon build --target wasm --release`
  全过；测试 **176/176**；`mypy --strict` 563 个源文件 0 报错；端到端 42 项断言全过，
  2 万次 × 6 类用例 `live=0` / `dropped=0`，批量 6.19×。

## [0.1.3] — 2026-12-13

修复验收反馈：生成的 Python 绑定对合法 `Option` / `Result` 签名支持不完整，部分接口留下不可调用的声明。

- `src/gen/symbols.mbt` 的 `wire_in` 补齐 `TypeExpr::Optional`（`T?` 后缀）分支。此前只有具名拼写
  `Option[T]` 能生成 `WMaybe`，而 `T?` 参数被规划器按 `unmarshalable-param` 跳过；`.pyi` 却照常声明，
  于是存根承诺了一个没有实现的调用。`T??` 仍按原规则拒绝。
- 同一文件的 `wire_out` 放宽 `Result[T, E]`：guest 只需要把 `E` 渲染成消息，所以 suberror 和内置标量
  （`Int` / `String` / `Bool` / `Double` 等）都可用，`Result[Int, String]` 这类签名现在可以绑定。
  没有 `to_string` 的自定义类型仍拒绝，以免生成编译不过的 guest。
- 新增 `generate_with_plan`，CLI 生成 `.pyi` 时与 guest 规划一起过滤：被拒的声明不再出现在存根里，
  `.pyi` 与 `.py` 的可调用集合一致。
- 回归测试 +4（175/175）；全语料 565 个 stub、`mypy --strict` 561 文件 0 报错；端到端 42 项断言、
  2 万次压力测试 `live=0` / `dropped=0`。

## [0.1.2] — 2026-11-28

适配 MoonBit 1.0 release candidate（moon `0.1.20261126` / moonc `1.0.0-rc1`）：

- `src/abi/codec.mbt`：三处 `Buffer::write_bytes` 改为 `write_bytesview`，字节输出不变。
- `src/gen/guest_gen.mbt`：生成的 `dispatch` 上局部标注 `#warnings("-deprecated")`。
  core 1.0 RC 给 `json::parse` 的 `max_nesting_depth` 加了 `label_migration(..., fill=false)`
  且无替代别名，生成器仍按接口原样投射可选参数，故只在生成代码里抑制这一类告警，
  其余告警保持开启；`--deny-warn` 重新全绿。生成物已按新语料重新产出。
- CI 新增显式的 `moon build --target wasm --release` 步骤，让检查 / 构建 / 测试三段都在门禁里可见。
- 全语料 565 个 `.mbti`、565 个 stub，`mypy --strict` 561 个源文件 0 报错；
  171/171 MoonBit 测试、`moon check / test / fmt --deny-warn`（wasm + js）全过。

## [0.1.1] — 2026-11-23

已发布至 mooncakes.io（`moon add gyyyy6/moonbridge@0.1.1`）。0.1.0 之后的所有内容都在这个版本里：
批量协议（S7）与适配 core `0.10.22` 的生成器修复。0.1.0 在新工具链下无法通过 `moon check`，
所以 0.1.1 是第一个能在 `moon 0.1.20261119 / moonc 0.10.22` 上直接安装使用的版本。

### 适配 core 0.10.22

CI 只装 `latest` 工具链，`moon 0.1.20261119 / moonc 0.10.22` 让 `MoonBit (check/test/fmt)` 与
`End to end` 两个 job 变红：新 core 废弃了五个 API，并把 `@lexbuf.StringScanner` 改成了只读类型。
以下修复都在生成器侧完成，生成物重新产出，没有手改 `src/guest_gen`。

- fix(gen): `Bytes::new(n)` → `Bytes::make(n, b'\x00')`（`src/gen/guest_gen.mbt` 四处模板）
- fix(gen): 「返回 `suberror` 值」的函数不再生成绑定。`DecodeContext::error` 原来会生成
  `wrap(JsonDecodeError, ...)`，而错误类由消息构造、`wrap` 又只接受对象基类，运行时与类型检查都过不去；
  现在按 `unmarshalable-return` 跳过——错误只以异常形式跨边界，这与 S5 的既有约定一致
- fix(gen): `StringScanner` 只读化后，重新生成即自动不再产出构造器与 `cursor` 写入，
  不再是「生成出编不过的代码」
- test: 探针包 `src/callbacks` 增加 `Cursor { mut pos, label }`；`bench/e2e.py` 与 `bench/bench.py`
  的 setter 用例改打它，字段写入的覆盖不再依赖标准库里恰好还有可变结构体
- chore: 重新生成 guest（core 语料 140 个接口 / 4,445 条声明 / 解析 100%）、重建 wheel
  （全语料 562 个接口 / 554 个存根，`mypy --strict` 558 文件 0 报错；wheel 629,953 B / 569 条目 /
  555 个 `.pyi` / guest wasm 386,651 B）
- 门禁：`moon check/test/fmt --deny-warn`（wasm + js）、171/171 测试、`mypy --strict` 144 文件 0 报错、
  `scripts/e2e.sh` 42 条断言 + 0 泄漏、wheel 安装后 14 项断言全绿

## [Unreleased] — 批量协议（S7 部分）

- feat(abi): 新增批量帧容器 `<u32 count>(<u32 len><frame>)*` 与 `mb_call_batch` 导出，复用既有 dispatch
- feat(runtime): `WasmHost.call_batch`、`Runtime.request_many` / `crossings`、公开 `run_batch()`，并为可批量函数自动生成 `<fn>_many`
- perf: 10 万次 `json::valid` 调用 4.034s → 0.687s（40.34 → 6.87 µs/call，5.87x），跨界次数 100,000 → 391
- test: 批次中途类型化失败仍 `live=0`（成功的帧在抛错前全部释放）；171/171 测试在 wasm + js 双目标通过
- docs: 新增 `docs/batching.md`（三个方向的评估与协议设计），同步 README、usage-guide、ADR 0001 与复盘

## [0.1.0] — 2026-11-06 ～ 2026-11-08

首批发布，覆盖 S0–S6。已发布至 mooncakes.io（`moon add gyyyy6/moonbridge@0.1.0`）。

- S0 宿主 ABI 可行性：wasm 导出、线性内存共享、UTF-8 往返；实测每次调用开销（nop 6.9 µs / 单参 16.6 µs）
- S1 接口 IR：手写 `.mbti` 递归下降解析器 + 类型图（拓扑序、Tarjan SCC、外部类型）
- S2 类型映射与 Python 代码生成：四级降级阶梯、命名规则、`mypy --strict` 校验
- S3 跨包句柄与运行时：世代句柄表、批量回收、wasmtime 宿主；真实 `json` 包端到端，10 万次 0 泄漏
- S4 生成 guest 与对象模型：一份 `Plan` 两半投影，dispatch 表 270 行手写 → 1161 行生成；对象可构造 / 读 / 写
- S5 容器、回调与异常：`Array` / `Map` / `Option` / `Result` / 函数值跨边界，`suberror` → Python 异常类
- S6 PEP 517 打包：自写 219 行构建后端、`requires = []`、两次构建 sha256 一致、仓库外安装后 11 项断言全绿
- 工程：CI 六 job（check / test / fmt 双目标、REUSE、语料、`mypy --strict`、端到端、spike）；Apache-2.0 + REUSE 标注

修复（均由断言而非人工 review 发现，详见 `docs/development-retrospective.md`）：

- 0 号句柄被当作"没有对象"，首份文档永不释放
- 导出函数返回值泄漏（41 字节 / 次；改用 `FixedArray[Byte]` 复用后往返 46 → 34 µs）
- 世代计数器回绕（每 1023 次释放漏一份文档）
- enum 未登记 `moon_type_id`，`close()` 报成功但 guest 未释放
- `Option[T]` 解码器与 `T` 同名去重导致生成的 `dec_*` 未定义
