# MoonBridge

[![mooncakes.io](https://img.shields.io/badge/mooncakes.io-gyyyy6%2Fmoonbridge-blue)](https://mooncakes.io/docs/gyyyy6/moonbridge)

**把 MoonBit 模块变成可 `pip install` 的 Python 包。**

**v0.1.7 发布文件** · [随包 wheel](dist/moonbridge-0.1.7-py3-none-any.whl) · [项目归属声明](NOTICE) · [MoonBit Core 许可证](third_party/moonbitlang-core/LICENSE) · [上游 NOTICE 全文](third_party/moonbitlang-core/NOTICE)

在仓库根目录运行 `python scripts/check_wheel_licenses.py` 即可核验随包文件，无需安装 MoonBit 或 Python 依赖。

MoonBridge 读取 `moon info` 生成的公开接口，生成 Python 模块、类型存根与 MoonBit 端的调用代码。打包后的 wheel 包含 Python 运行时和编译好的 WebAssembly 模块。

| 想验证的内容 | 入口 |
| --- | --- |
| 随包示例 | 按下方 Quick Start 安装 v0.1.7，运行 19 项检查 |
| 运行时隔离与类型 | 安装随包 wheel 后运行 `python -I examples/check_runtime.py`。安装 mypy 后再运行 `python -m mypy --strict examples/check_runtime.py` |
| 用自己的函数生成 wheel | 在当前源码中运行 `bash scripts/library.sh examples/mylib.mbt`，见[单文件教程](docs/usage-guide.md#31-从单文件生成-wheel) |
| 从源码完整复测 | 安装 MoonBit、Node.js、Bash、Python 和 `wasmtime` 后运行 `bash scripts/e2e.sh`，产物在 `dist/rebuilt/` |

**可调用范围**　v0.1.7 wheel 含 584 个 `.pyi` 文件，其中 json、builtin、lexbuf 和 callbacks 四个包带有可执行的 Python 绑定。语料解析成功只说明能读取接口。实际可调用的函数取决于绑定计划和编入 guest 的实现。单文件构建和批量函数类型提示见 [更新记录](CHANGELOG.md)。

```text
moon.mod  ──moon info──▶  接口 IR  ──typemap──▶  代码生成  ──▶  wheel
                                                        │
                                          MoonBit 运行时（句柄/ABI）
                                                        │
                                            wasm 模块
```

## Quick Start

先克隆仓库并进入项目目录。使用预编译包建议选择 Python 3.13。源码开发请使用 **moonc 1.0.0-rc3**、Node.js 18+ 和 Bash，发行包所用 core 版本为 `1.0.0-rc3+59b6157b9`。

```bash
git clone https://github.com/gyyyy6/MoonBridge.git
cd MoonBridge
```

三条命令，从零到调用一个真实的 MoonBit 函数。**只要 Python 3.9+**：不需要懂 wasm、
不需要装 MoonBit 或 C 工具链、不需要配置任何路径；`wasmtime` 由 `pip` 自动带上。

先在**仓库根目录**建一个干净的虚拟环境（推荐：保证下面三条命令无缓存、无多余依赖）：

```bash
python -m venv .venv
# Windows PowerShell → .\.venv\Scripts\Activate.ps1
# Windows cmd        → .venv\Scripts\activate.bat
# macOS / Linux      → source .venv/bin/activate
```

然后复制粘贴这 3 条命令（Windows / macOS / Linux 通用；除 Python 3.9+ 和首次联网外，
不需要安装任何额外软件、工具链或依赖）：

```bash
python -m pip install ./dist/moonbridge-0.1.7-py3-none-any.whl

python -c "import moonbridge; moonbridge.install(); from moonbridge import moonbitlang__core__json as m; print('valid:', m.valid('[1, 2, 3]'))"

python scripts/wheel_smoke.py
```

预期 `valid: True`，随后 19 项检查全部 `ok`、末行 `wheel installed and functional`。
`moonbridge.install()` 会加载 wheel 内置的 wasm guest；第 3 步依次验证 JSON 往返、
对象构造与字段读取、`list` / `dict` / `lambda` 跨边界、类型化异常，以及结束时句柄归零。
首次安装需要联网一次（拉取 `wasmtime`）。

**[使用手册](docs/usage-guide.md)** —— 面向完全不懂 MoonBit 的 Python 开发者：环境准备（Windows/macOS/Linux）、安装 / 导入 / 调用 / 异常处理、把**自己的** MoonBit 库变成 Python 包、以及 5 个常见坑的解法。

[早期版本的 Quick Start 动画](docs/quickstart-demo.gif)仅展示流程。请使用上面的 v0.1.7 命令。

> 动画里的输出取自干净 venv 的真实执行结果，只有 venv 的绝对路径缩写为 `<venv>/...`。
> 完整可复现链路是 `bash scripts/e2e.sh`，打包细节见 [S6 打包](docs/s6-wheel.md)。

## 安装

MoonBridge 以两种形态分发：

- **MoonBit 模块**（已发布到 mooncakes.io）：`moon add gyyyy6/moonbridge`
  包页：<https://mooncakes.io/docs/gyyyy6/moonbridge> ｜ 版本 `0.1.7` ｜ Apache-2.0。
- **Python wheel**：`pip install ./dist/moonbridge-0.1.7-py3-none-any.whl`（见上方 Quick Start）。
  预编译的 wheel **随仓库一起提交**，克隆下来即可安装，不需要 MoonBit 工具链；
  想从源码重建用 `bash scripts/e2e.sh`。完整用法见 [用户手册](docs/usage-guide.md)。

在独立 MoonBit 项目中运行 `moon add gyyyy6/moonbridge@0.1.7` 后，可在 `moon.pkg` 中导入 `gyyyy6/moonbridge/abi` 等子包。生成脚本与 wheel 随 GitHub 仓库提供。

### 用自己的函数生成 Python 包

在新的虚拟环境中执行以下命令。示例源码见 [mylib.mbt](examples/mylib.mbt)，环境准备见[单文件教程](docs/usage-guide.md#31-从单文件生成-wheel)。

```bash
bash scripts/library.sh examples/mylib.mbt
python -m pip install ./dist/custom/moonbridge-0.1.7+local-py3-none-any.whl
python -I examples/check_mylib.py
```

预期输出为 `Custom wheel passed: add, greet, Option, batch, Result`。可将示例文件换成独立可编译的单个源码文件，并对应修改调用代码。多包项目还需配置导入和绑定范围。

### v0.1.7 验证结果

| 检查 | 结果 |
| --- | --- |
| MoonBit 测试 | Wasm 188 项、JS 192 项通过，另有 5 组 CLI 集成测试 |
| 真实接口 | 169 份标准库接口和 422 份依赖接口，19,550 条声明 |
| 全量生成 | 加入 callbacks 后有 584 份存根，mypy 严格检查 588 个源文件通过 |
| 运行时 | 六组各 10 万次调用，最终 `live=0`、`dropped=0` |
| 安装与再分发 | 19 项安装检查，另校验四份许可与声明以及 RECORD |

Wasm 单元测试器无法提供 Python 的回调导入。JS 额外执行 4 项 [guest 白盒测试](src/guest_gen/guest_wbtest.mbt)，覆盖可空值、句柄复用、非法释放帧和 JSON 派发。Wasm 由 Python 加载后执行端到端与安装检查。CI 输出 MoonBit 覆盖率，独立进程中的 Node 和 Python 调用单独验证。

> 以下为各阶段完成时的历史数据。当前交付物以文首说明和 [CHANGELOG](CHANGELOG.md) 为准。
>
> 状态：**S0 通过、S1 通过、S2 通过、S3 通过、S4 通过、S5 通过、S6 通过**（2026-11-06）。
> S0：调用 ABI、内存共享、宿主↔MoonBit 字节流、UTF-8 往返全部跑通，实测见
> [spikes/01-wasm-python](spikes/01-wasm-python/)。
> S1：`.mbti` 解析器 + 类型图，在 **501 个真实接口文件 / 17,793 条声明**上 100% 通过，
> 见 [S1 语料报告](docs/s1-corpus-report.md)。
> S2：类型映射 + Python 代码生成，**501 个包生成 stub，`mypy --strict` 0 报错**，
> 见 [S2 映射与生成](docs/s2-type-mapping.md)。
> S3：跨包句柄与生命周期，**真实 json 包端到端跑通，10 万次调用 0 泄漏、guest 内存逐字节不变**，
> 见 [S3 运行时](docs/s3-runtime.md)。
> S4：**guest 侧也由生成器产出**，对象能被构造、读、写；10 万次 × 6 个用例共 150 万帧，
> 内存曲线平直、`live=0`、`dropped=0`，见 [S4 对象模型](docs/s4-object-model.md)。
> S5：`Array` / `Map` / `Option` / `Result` / 回调 / 异常字段全部可跨边界——Python 的 `list`、
> `dict`、`lambda` 直接传，MoonBit 的 `suberror` 变成 Python 的 `except` 类，
> 见 [S5 容器与回调](docs/s5-containers-and-callbacks.md)。
> S6：**打成真正的 wheel**——487 KB，573 个条目，`requires = []` 的自写 PEP 517 后端，
> 可复现构建；`pip install` 之后 `import moonbridge; moonbridge.install()` 即可用，
> 见 [S6 打包](docs/s6-wheel.md)。
> **批量协议（2026-11-13）**：`mb_call_batch` 一次跨越跑 N 帧，10 万次 `valid()`
> 从 **40.34 μs/次降到 6.87 μs/次（5.87×）**，跨越次数 100,000 → 391，
> 171/171 测试与 10 万次 0 泄漏不回退，见 [批量协议报告](docs/batching.md)。

> **开发复盘与「AI 可解释」证据索引**：[docs/development-retrospective.md](docs/development-retrospective.md) —
> 关键架构决策（wasm 优先、Plan 模型）、AI 工具在开发流程中的角色，以及
> 「每一个技术选择该翻哪个文件、跑哪条命令才能解释」的对照表。

---

## 为什么要做这个

MoonBit 已经能编译到 wasm / wasm-gc / js / native，但**别的语言调用 MoonBit 仍然要靠手写胶水**。
生态里现有的跨语言能力是零散的：

| 目标语言 | 现有方案 | 形态 |
| --- | --- | --- |
| Node.js | `unmbt/napi-mbt` | 生成 Node-API 绑定（仅 Node） |
| Java / Android | `Nanaloveyuki/ajni` | JNI 双向运行时（仅 Java） |
| C | `icyaaaww/moonbind` | 从 C 头文件生成 MoonBit 绑定（**反方向**） |
| TypeScript | `mizchi/ts` | TS ↔ MoonBit 桥接 |
| **Python** | 本项目 MoonBridge | 生成 Python 绑定和 wasm guest，构建可安装的 wheel |

MoonBridge 的主要能力包括以下四项。

1. **通用性**：通过同一套生成器处理不同包的公开接口。单文件入口适用于独立的 MoonBit 源码，多包项目需要配置导入和绑定范围。
2. **所有权协议**：GC 托管对象通过句柄表跨越边界，宿主永远不会拿到悬垂指针；
3. **类型保真**：MoonBit 的 `enum` / `Option` / `Result` / 泛型映射成 Python 侧有类型的对象，
   而不是 `dict` 与 `Any`；
4. **可安装**：产出符合 PEP 517 的 wheel，`pip install` 即用，不需要用户懂 wasm。

---

## Spike 01 结论（已验证）

| 验证项 | 结果 |
| --- | --- |
| `#export_name` 导出 | `mb_add` / `mb_fib` / 缓冲与字符串函数全部可见 |
| 线性内存导出 | 需 `options(link: {"wasm": {"export-memory-name": "memory"}})` |
| 参数表示 | `String` / `Bytes` 参数是**单个 i32 对象指针** → 必须走句柄协议 |
| 宿主写入 → MoonBit 读 | 写 16 字节，MoonBit 校验和 1626 一致 |
| MoonBit 写 → 宿主读 | 读回 `b'AAAAAAAA'` |
| UTF-8 往返 | `你好, MoonBit 🚀` → 13 个码位 / 20 字节，往返字节一致 |
| 每次调用开销 | 本机 wasmtime-py 基线：`nop` 6.9 μs，单参 16.6 μs；MoonBit `add` 22.7 μs |

最后一行决定了架构：**瓶颈在 Python 绑定层，不在 MoonBit**。因此高频路径必须走
"批量调用 + 缓冲协议"（一次跨越处理 N 个元素），并且 native(C ABI) 后端要作为性能选项保留。
**该批量协议已于 2026-11-13 实现并验证**：10 万次 `valid()` 从 40.34 μs/次降到
6.87 μs/次（**5.87×**），跨越次数 100,000 → 391，详见 [批量协议报告](docs/batching.md)。
决策依据见 [ADR 0001](docs/decisions/0001-wasm-first.md)。

---

## S1：接口解析与类型图

`moon info` 输出的 `.mbti` 是纯文本接口，但它是**生成的**、且随工具链版本演进的。
MoonBridge 用一个手写递归下降解析器把它读成 AST，再建成类型图：

```text
.mbti  ──lexer──▶ token ──parser──▶ AST ──graph──▶ 类型图
                                                  │
                                     依赖顺序 / 互递归组 / 外部类型
```

```bash
# 解析若干接口文件，逐文件汇报，任一失败则退出码非 0
moon run --target js src/cli -- path/to/pkg.generated.mbti ...

# 跑真实语料（标准库 + 20 个已发布模块及其依赖）
bash scripts/corpus.sh all
```

已覆盖的语法（全部由真实语料逼出来，明细见
[S1 语料报告](docs/s1-corpus-report.md#语料逼出来的语法缺口)）：泛型与 trait 约束、
函数类型、`T??`、`&Trait`、`async fn`、`raise` / `raise E` / `noraise` / `nocancel`
及其 `+` 组合、`pub(all)` / `pub(open)` / `priv`、`mut` 字段、构造器标签字段、
`const` 字面量、`type X = Y` 别名、重导出块、旧式 `import( … )` 块。

类型图回答三个生成器必需的问题：**先发哪个类型**（`topo_order`）、
**哪些类型互相递归必须一起产**（`cycles`，Tarjan SCC）、
**哪些类型不在本包**（`external_names`，交给宿主类型表）。

## S2：类型映射与 Python 代码生成

解析出的类型图要变成 Python 能理解的东西，中间要过两道关：**类型映射**（MoonBit 类型
→ Python 注解）和**命名**（MoonBit 标识符 → 合法且不遮蔽的 Python 标识符）。

```text
AST  ──typemap──▶ PyType ──render──▶ .pyi
      │                              │
   降级阶梯（4 级，每级都记账）        mypy --strict 校验
```

```bash
# 全语料生成 + mypy strict（需要 python + mypy）
bash scripts/gen.sh all
bash scripts/gen.sh core    # 仅标准库，离线可跑
```

映射结果只有四种，按保真度从高到低：**直接对应**（`Int`→`int`）、**透明擦除**
（`&T`、`T??`）、**句柄**（包内类型 → 生成类，值留在 MoonBit 堆上，跨边界的是不透明整数）、
**降级为 `Any`**。第四级从不静默：每个 `Any` 都带一条原因记录，`--gen` 按原因汇总：

```text
stubs=501 failed=0 types=1937 funcs=4789 fields=3733 skipped=7
degraded: foreign=4812 unknown=890 result=130 higher-order=699 arity=0 async=81
```

（S2 当时的数字。S3 引入世界索引后 `foreign` 降到 605、`unknown` 降到 255。）

两处刻意的选择：函数类型降级为 `Any` 而**不是** `Callable`（没有回调蹦床，写 `Callable`
等于承诺一条走不通的路）；stub 之间**互不 import**（MoonBit 包图含 48 个环，跨包类型走 `Any`，
保证每个 `.pyi` 独立可检查）。完整映射表、命名规则、以及 mypy 逼出来的六类问题见
[S2 映射与生成](docs/s2-type-mapping.md)。

## S3：跨包句柄与运行时

前两段产出的是一份"说得对"的接口。这一段让它能真的调起来：跨包导入补上、句柄表跑起来、
wasmtime 接进来，然后拿真实的 `moonbitlang/core/json` 验一遍。

```text
.mbti ──▶ stub(.pyi)   类型检查器读的那一份
     └──▶ module(.py)  解释器执行的那一份   ┐
                                            ├─ 同一次遍历，签名不可能与函数体不符
     世界索引 ──▶ from . import <stem>       ┘
                                            │
     Python 对象 ──handle id──▶ 句柄表 ──▶ MoonBit 堆 ──▶ wasm guest
                    ◀──批量回收 / close() / with──┘
```

```bash
# 生成 + 端到端 + 10 万次调用基准，任一泄漏即退出码非 0
bash scripts/e2e.sh
```

三个数字说明这一段到底做了什么：

| | S2 | S3 |
|---|---|---|
| 跨包类型降级为 `Any` | 4812 处 | **605 处**（剩下的真的不在语料里） |
| 生成的模块间导入边 | 0 | **566**（276 个模块） |
| 10 万次调用的 guest 内存 | — | **64 KiB 不变**，句柄表归零 |

基准还抓到了三个都不报错、只体现在曲线上的 bug：0 号句柄被当成"没有对象"（第一份文档永不释放）、
导出函数的返回值泄漏（41 字节/次）、世代计数器回绕（每 1023 次漏一个）。三个都写进
[S3 运行时](docs/s3-runtime.md)，包括怎么二分定位的。

## S4：生成 guest 与对象模型

S3 的绑定只有一半是生成的：`.py` / `.pyi` 从接口推出来，**guest 的 dispatch 表是手写的**。
手写的表会漂——它不会因为编译失败被发现，只会在某次调用悄悄返回错的字段。S4 把这个缺口补上：

```text
                    ┌──────────── Plan ─────────────┐
.mbti ──▶ World ──▶ │ Sym[]        符号/形状/标签    │ ──┬──▶ .py / .pyi   调用方
 (S1)     (S3)      │ HandleSlot[] 每类型一张句柄表   │   └──▶ guest.mbt    应答方
                    └───────────────────────────────┘
```

一份计划，两半投影，**两半不可能不一致**。顺带把"看得见"变成"用得上"：生成的类现在真的能
`Position(3, 7)`、读 `line`、写 `cursor`。

| | S3 | S4 |
|---|---|---|
| guest 侧 dispatch | 手写 270 行 | **生成 1161 行**（`--guest` / `--guest-out`） |
| 句柄表 | 手写 12 张 | **按用到的具体类型生成** |
| 生成类的可调用成员 | 只有方法 | 方法 + `__init__` + `@property` + setter |
| 端到端断言 | 调通 + 释放 | 构造、读、写、句柄实参、`dropped=0` |
| 10 万次基准 | 4 个用例 | 6 个用例，150 万帧，内存平直 |

验收又抓到一个不报错的泄漏：`parse` 返回 `Json` 的句柄，而 `Json` 是 **enum**，
`render_enum` 从来没写 `moon_type_id`——`close()` 发出 `release_tag(0, id)`，guest 里没有 tag 0 的表，
**什么都没释放**，Python 侧却把这次释放算成功。只有 `Runtime.dropped` 看得见它。
细节见 [S4 对象模型](docs/s4-object-model.md)。

## S5：容器、回调与异常

到 S4 为止，能调的函数都是**标量函数**：`Array`、`Map`、`Option`、`Result`、函数值全在
`unmarshalable-param` 这一格里。S5 把这一格清掉，Python 侧不需要任何新类型：

```python
Json.array([Json.number(1.0), Json.string("two")])   # list -> Array[Json]
Json.object_({"a": Json.number(1.0)})                # dict -> Map[String, Json]
mcb.call_with(lambda x: x + 2, 40)                   # callable -> Int32 id
try: mjson.parse("{oops")
except mjson.ParseError as exc: ...                  # suberror -> except 类
```

回调是这里唯一需要新机制的东西：wire 上只有一个 `Int32` id，guest 通过 **wasm import**
回头调用宿主，所以回调发生在 guest 栈上——没有协程、没有重放、没有第二个线程。

| | S4 | S5 |
|---|---|---|
| wire 形状 | 8 个标量 | 递归树（`WArr` / `WMap` / `WRes` / `WCall`） |
| guest 符号 | 49 | **54** |
| `unmarshalable-param` | 15 | **14** |
| 端到端断言 | 29 | **42** |

验收抓到的是一类"只在重新生成之后才红"的 bug：`Option[T]` 的解码器就是 `T` 的解码器，
于是按名字去重时 `WMaybe(WInt)` 会把 `dec_int` 这个名字占住却什么都不写，真正的报错出现在
生成物的 `dec_int is unbound`。名字和形状不是一对一，这一课写在
[S5 容器与回调](docs/s5-containers-and-callbacks.md) 里，连同"回调通道被建立 ≠ 通得过"
（`debug_assert` 在 release 下被编译掉，实测 0 次调用）一起。

## S6：wheel

前五个阶段的产物是"能跑的一堆文件"。S6 的验收只有一句：

```bash
pip install ./dist/moonbridge-0.1.7-py3-none-any.whl
python -c "import moonbridge; moonbridge.install()"
```

构建系统使用项目自带的 PEP 517 后端（`pack/moonbridge_build.py`），`requires = []`——用户不必为了装这个包先装
setuptools，断网也能构建。wheel 里是可移植的 wasm 与 584 个 `.pyi`，`Tag: py3-none-any`
由 `Requires-Dist: wasmtime>=20` 兜住平台差异。

| | S5 | S6 |
|---|---|---|
| 分发形态 | `_gen/` 一个目录 | **`moonbridge-0.1.7-py3-none-any.whl`**（443,910 字节 / 602 条目） |
| 构建依赖 | — | **0**（标准库） |
| 构建可复现 | — | 两次构建 sha256 相同，且与 pip 驱动后端的结果相同 |
| 安装后的初始化 | 传 wasm 路径 | `moonbridge.install()` |
| 安装后功能断言 | — | 19 项全绿，`live=0` |

打包脚本最小心的地方是**从仓库外跑冒烟测试**：在仓库根目录 `import moonbridge` 会找到
`_gen/`，wheel 少一个文件也照样"通过"。细节见 [S6 打包](docs/s6-wheel.md)。

## 批量协议（Batching）：一次跨越处理 N 次调用

S0 测出单次往返 6.9–22.7 μs，[ADR 0001](docs/decisions/0001-wasm-first.md) 因此要求
"hot path 一律批量"，但当时只写了计划。这一段把它兑现：新增一个 wasm 导出
`mb_call_batch`，把 N 帧打包进**一次**宿主跨越——N 次调用摊薄成一次 wasm 调用、
一次内存写、一次内存读。

```text
旧：for x in xs: mjson.valid(x)    →  N × (encode + wasm call + read + decode)
新：mjson.valid_many([(x,) ...])   →  1 × (encode N + wasm call + read + decode N)
```

当前源码为每个**可批量**的自由函数自动产出 `<fn>_many`（可批量 = 至少一个参数、全位置参数、且参数里没有函数值；
labelled / optional 参数或回调在元组里没有无歧义的位置，仍走单次调用）。
低层入口是 `moonbridge.run_batch(symbol, calls, wrap=...)`，供自定义批量使用。

```python
import moonbridge
from moonbridge import moonbitlang__core__json as mjson

moonbridge.install()
mjson.valid_many([('{"a": 1}',), ("{oops",), ("[]",)])   # [True, False, True]
```

### 早期版本的 10 万次实测（Windows 11 / Python 3.13 / wasmtime 50.0.1，batch size 256）

| 模式 | 总耗时 | 每次调用 | 宿主跨越次数 |
| --- | --- | --- | --- |
| 循环单次调用 `valid()` × 100,000 | 4.034 s | **40.34 μs** | 100,000 |
| `valid_many` 批量 × 100,000 | 0.687 s | **6.87 μs** | **391** |
| **加速比** | | **5.87×** | **256× 更少的跨越** |

同一测量重跑 3 次：5.87× / 5.89× / 5.97×（中位数 **5.89×**）。6.87 μs 已落到 S0 的
纯 wasm `nop` 基线（6.9 μs）附近——剩下基本是 MoonBit 自己执行 `valid` 的成本，
绑定层被摊薄到接近零。

### v0.1.7 回归检查

- `moon test --deny-warn` **Wasm 188/188、JS 192/192**、`moon fmt --check`、
  `mypy --strict`（588 个源文件，0 报错）、`reuse lint` 通过。
- 6 组各 10 万次调用结束时，`live=0`、`dropped=0`、
  guest 内存平直（192 / 384 KiB）。
- 批量路径额外断言：返回句柄的批量调用全部 `close()` 后 `live=0`；**在一批中间插入一个
  `ParseError`** 仍能抛出类型化异常且 `live=0`。guest 会把整批跑完，失败帧之后的成功帧
  也会造句柄，所以 fail-fast 必须先给所有成功帧建立 Python 所有者再统一释放——这个坑是
  实测抓到的，已固化成基准断言。

三方向的评估依据、字节级帧格式、生成规则与已知边界见
**[批量协议报告](docs/batching.md)**；决策依据见 [ADR 0001](docs/decisions/0001-wasm-first.md)。

## 开发

在独立的 Python 3.13 环境中安装开发依赖。Windows 请使用 Git Bash。打包前会比对当前 core 版本和两份上游文本。若工具链改变，请同步复核归属与生成代码。

```bash
python -m pip install wasmtime==50.0.1 mypy "reuse[charset-normalizer]"
moon version --all
# MoonBit 侧
moon check --deny-warn
moon test --deny-warn
moon check --target js --deny-warn
moon test --target js --deny-warn
moon build --target wasm --release
moon fmt --check
python scripts/test_cli.py
python scripts/check_wheel_licenses.py
python -m reuse lint

# 语料（core 子集离线可跑；all 需要网络）
bash scripts/corpus.sh core
bash scripts/corpus.sh all

# 复现发行包时先全量生成。干净目录直接跑 e2e.sh 仅收集标准库与 callbacks
bash scripts/gen.sh all

# 生成 + 端到端 + 10 万次基准（含单次 vs 批量对比；需要 python + wasmtime）
bash scripts/e2e.sh
BENCH_CALLS=20000 bash scripts/e2e.sh   # 快速跑一遍

# 用自己的单个 .mbt 文件生成 wheel，输出在 dist/custom/
bash scripts/library.sh examples/mylib.mbt

# 只打包：构建 wheel、装进临时 venv、从仓库外冒烟测试
bash scripts/wheel.sh
bash scripts/wheel.sh --keep-venv       # 留着 venv 检查

# Spike 复现（需要 Python 3.10+ 与 wasmtime）
cd spikes/01-wasm-python/module && moon build --target wasm --release && cd ..
python bridge_test.py module/_build/wasm/release/build/moonbridge-spike.wasm
```

> CLI 在 JS 后端运行。文件读写、目录创建与退出码设置通过 `extern "js"` 接入 Node.js。

工具链：MoonBit `0.1.20261218`（moonc `1.0.0-rc3`）/ Python 3.13 / wasmtime 50.0.1。

> **2026-12-27：moonc `1.0.0-rc3` 适配**。重新生成 guest，更新上游 NOTICE 和 wheel。详见 [CHANGELOG](CHANGELOG.md)。

> **工具链漂移**是这个项目的常态而不是意外：CI 使用 `latest`（版本化下载地址返回 403），
> 而生成器的输入是编译器产出的 `.mbti`、输出是调用 core 的代码。所以 core 一升级，红是正常的，
> 修法固定三步：`bash scripts/corpus.sh core` 刷新语料 → 重新生成 guest →
> 在 `src/gen` 里修掉生成器对新 core 的不兼容。`0.1.20261119`（moonc `0.10.22`）这一轮修的是：
> `Bytes::new` 等五个废弃 API、`@lexbuf.StringScanner` 变成只读类型（构造器与 `cursor` 写入
> 都不可用，生成器改为跳过而不再产出编不过的代码）、以及「返回 `suberror` 值」的方法
> 不再生成 `wrap()`（错误只以异常形式跨边界）。

> **2026-11-28：moonc `1.0.0-rc1` 适配**。1.0 RC 把 `Buffer::write_bytes` 标为废弃，
> `src/abi/codec.mbt` 三处改用 `write_bytesview`；core 的 `json::parse` 给
> `max_nesting_depth` 加了 `label_migration(..., fill=false)`（无别名）。生成器仍按接口原样
> 投射可选参数，因此在生成的 `dispatch` 上局部标注 `#warnings("-deprecated")`，其他告警不变。
> 此后 `moon check / test / fmt --deny-warn` 在 wasm + js 双目标全过。

> **2026-12-14：moonc `1.0.0-rc2` 适配**。rc2 从发布接口里移除了 `V128` 的实验性方法
> `V128::equal` / `V128::to_string`，而仓库里的 guest 仍按 rc1 接口生成，CI 装 `latest`
> 后编译时触发 `alert_experimental`，`--deny-warn` 判红。修法是标准三步：刷新 core 语料
> （144 个接口文件）→ 重新生成 guest（不手改生成物）→ 规划器新增规则，把实验性
> builtin SIMD 类型的方法按 `experimental-receiver` 跳过，避免它再次出现在接口里时又生成
> 编译不过的调用。`moon check / test / fmt --deny-warn`、wasm + js 双目标、release 构建
> 重新全绿，测试 176/176。

---

## 路线图

- [x] **S0** 宿主 ABI 可行性：wasm 导出、内存共享、UTF-8 往返
- [x] **S1** 接口 IR：解析 `moon info`，覆盖 struct / enum / 泛型 / trait / 别名
      （501 个真实接口文件 100% 通过，见 [报告](docs/s1-corpus-report.md)）
- [x] **S2** 类型映射与代码生成：501 个包生成 `.pyi`，`mypy --strict` 0 报错
      （见 [报告](docs/s2-type-mapping.md)）
- [x] **S3** 跨包句柄与生命周期：真实 json 包端到端可调，10 万次往返 0 泄漏、内存不涨
      （见 [报告](docs/s3-runtime.md)）
- [x] **S4** 生成 guest 与对象模型：dispatch 表与句柄表由计划产出，对象可构造/读/写，
      10 万次 × 6 用例 150 万帧 0 泄漏（见 [报告](docs/s4-object-model.md)）
- [x] **S5** 容器、回调与异常字段：`Array` / `Map` / `Option` / `Result` / `Callable` 全部可跨边界，
      `suberror` 变成 Python 异常类（见 [报告](docs/s5-containers-and-callbacks.md)）
- [x] **S6** PEP 517 打包与真实包端到端：自写构建后端（零依赖、可复现），
      `pip install` 后 `import moonbridge` 即可用（见 [报告](docs/s6-wheel.md)）
- [x] **S7 批量协议（Batching）**：`mb_call_batch` + 自动生成的 `*_many` + `run_batch`；
      10 万次 `valid()` **5.87× 加速**（40.34 → 6.87 μs/次），0 泄漏
      （见 [报告](docs/batching.md)；兑现 ADR 0001 第 2 条）
- [ ] **S8** native(C ABI) 后端、文档站（CI 双目标矩阵与 REUSE 合规已在 S6 后补齐）

逐版本的改动见 [CHANGELOG.md](CHANGELOG.md)。

---

## 与现有生态的关系

MoonBridge 不重新实现任何已有能力：JSON、CSV、正则、压缩等一律复用 mooncakes 上的包，
它只负责**把它们的接口翻译到 Python**。如果你在找一个 JSON 查询引擎，请用
`moonbit-community/moonbit-jq`；MoonBridge 的价值在于让那类库能被 Python 直接调用。

---

## 许可证

本项目以 **Apache-2.0** 发布，全文见 [LICENSE](LICENSE)；逐文件版权与许可声明在
[REUSE.toml](REUSE.toml)，`reuse lint` 通过。

### wheel 里的再分发归属

`moonbridge/_guest.wasm` 是 `src/guest_gen/guest.mbt` 经
`moon build --target wasm --release` 编译出来的 WebAssembly，编译器会把 guest 调用的
**MoonBit 标准库**（`moonbitlang/core` 的 `json` / `builtin` / `lexbuf`）一起链进二进制。
因此每个 wheel 都在以目标码形式再分发 Apache-2.0 代码，而不只是分发本项目自己的源码。
Apache-2.0 第 4 条要求接收者拿到许可证副本，`moonbitlang/core` 的 `NOTICE` 还包含
fdlibm / V8 / Go / musl / FreeBSD / Arm / Rich Felker / Orson Peters 等第三方条款，
要求在二进制再分发中保留声明。

所以每个 wheel 的 `moonbridge-<version>.dist-info/licenses/` 下都带四个文件：

| 文件 | 内容 |
| --- | --- |
| `LICENSE` | 本项目 Apache-2.0 全文 |
| `NOTICE` | 本项目声明 + 上游组件清单（模块、版本、来源、许可） |
| `THIRD-PARTY-moonbitlang-core-LICENSE.txt` | 上游 `moonbitlang/core` 的 Apache-2.0 全文 |
| `THIRD-PARTY-moonbitlang-core-NOTICE.txt` | 上游 `NOTICE` 逐字副本（含第三方条款） |

上游原件存放在 [`third_party/moonbitlang-core/`](third_party/moonbitlang-core/)
（版本 `1.0.0-rc3+59b6157b9`，取自构建 guest 的同一条工具链），由
`scripts/wheel.sh` 在打包前核对工具链中的两份原件。使用自定义工具链时，请让
`MOON_HOME` 指向构建 guest 的工具链根目录。打包后和 CI 中，
`scripts/check_wheel_licenses.py` 逐字节比对四份文件，校验 `RECORD` 中所有条目的哈希与大小，并核对 `METADATA` 中的 `License: Apache-2.0`。
`wasmtime` 是运行时依赖（Apache-2.0 WITH LLVM-exception），由 `pip` 单独安装，不在 wheel 内。
