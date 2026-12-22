# numradix

[![CI](https://github.com/clearnature/numradix/actions/workflows/ci.yml/badge.svg)](https://github.com/clearnature/numradix/actions/workflows/ci.yml)

使用 Python 内置 `int` 处理**标准三进制（base 3，数字 0–2）**与**标准十二进制
（base 12，数字 0–9、A/B）**的零依赖库。

> “标准三进制”指普通的三进制数字 `0/1/2`，**不是**平衡三进制（`-1/0/1`）。
> 本库是第三方参考实现，不是 CPython 标准库的一部分，也不会改变 Python 语法：
> 不支持 `0t...` 字面量，也不能让内置 `format(n, "t")` 生效。

## 特性

- 值类型始终是普通 `int`，无自定义数值类，和现有代码、算术运算直接互操作。
- `base3`、`base12` 专用 API；同时提供 bases 2–36 的通用 `parse` / `format`。
- 严格模式默认拒绝空白和下划线；宽松模式允许首尾空白和数字间单个 `_`。
- 十二进制默认 ASCII 数字 `0-9A-B`（大小写输入均可，默认输出大写）；
  可选 Unicode 数字 `↊`（U+218A，10）、`↋`（U+218B，11）。
- 错误类型 `NumeralError(ValueError)`，带 `position` 和 `digit` 属性。
- 三进制输出按 18 位分块、十二进制按 8 位分块，使用查表减少 Python 循环。
- 纯 Python、零运行时依赖、类型标注完整（`py.typed`）。

## 安装

```bash
# 从源码安装（开发）
python -m pip install -e ".[dev]"

# 发布到 PyPI 后
python -m pip install numradix
```

要求 Python 3.10+。

## 快速开始

```python
from numradix import base3, base12, parse, format

# 标准三进制
base3.parse("2102")          # 65
base3.format(65)             # "2102"
base3.format(-65, group=3)   # "-2_102"
base3.parse(" 2_102 ", strict=False)   # 65

# 标准十二进制
base12.parse("A5")           # 125
base12.format(125)           # "A5"
base12.parse("86a")          # 1234（输入不区分大小写）
base12.format(1234)          # "86A"
base12.format(1234, upper=False)       # "86a"
base12.format(1234, unicode_digits=True)  # "86↊"

# Unicode 数字输入必须显式允许
base12.parse("↊5", allow_unicode_digits=True)  # 125
base12.parse("↊5")                            # 抛出 NumeralError

# 通用入口（2–36 进制）
parse("FF", 16)              # 255
format(255, 16)              # "FF"
format(1234, 12, group=2)    # "8_6A"

# 校验
base3.is_valid("2102")       # True
base3.is_valid("2103")       # False
base3.validate("2102")       # None；无效时抛出 NumeralError
```

## API

| 函数 | 说明 |
|---|---|
| `base3.parse(text, *, strict=True, max_digits=None) -> int` | 解析标准三进制 |
| `base3.format(value, *, group=0, sep="_") -> str` | 格式化为标准三进制 |
| `base12.parse(text, *, strict=True, allow_unicode_digits=False, max_digits=None) -> int` | 解析标准十二进制 |
| `base12.format(value, *, upper=True, unicode_digits=False, group=0, sep="_") -> str` | 格式化为标准十二进制 |
| `base3.validate(...)` / `base12.validate(...)` | 无效时抛出 `NumeralError`，否则返回 `None` |
| `base3.is_valid(...)` / `base12.is_valid(...)` | 返回 `bool` |
| `numradix.parse(text, base, ...)` | 通用解析，`2 <= base <= 36` |
| `numradix.format(value, base, ...)` | 通用格式化 |
| `numradix.validate(text, base, ...)` / `is_valid(text, base, ...)` | 通用校验 |
| `numradix.NumeralError` | 解析/格式错误异常，继承 `ValueError` |

完整语法、边界规则和错误语义见 [docs/SPEC.md](docs/SPEC.md)。

### 严格模式与宽松模式

- **`strict=True`（默认）**：可选 `+` 或 `-`，后接连续数字；不允许空白、下划线和进制前缀。
  前导零可以接受，输出总是去掉无意义的前导零。
- **`strict=False`**：允许首尾空白；允许数字之间的单个 `_`（例如 `1_2`、`-A_5`）。
  空串、仅符号、连续下划线、首尾下划线、内部空白仍然非法。

### 分组与 Unicode

- `group > 0` 时从右向左每 `group` 个数字插入一个 `sep`（默认 `_`）；符号不计入分组。
  默认分隔符 `_` 的输出可以用 `strict=False` 重新解析。分组只是显示功能，规范输出不带分组。
- 十二进制输出默认 `A`/`B`；`upper=False` 输出 `a`/`b`；`unicode_digits=True` 时输出
  `↊`/`↋`（此时忽略 `upper`）。
- 三进制没有字母大小写或 Unicode 数字选项。

### 长度限制

`parse` 在语法校验后调用 CPython 的 `int(string, base)`。Python 3.11+ 对非 2 的幂进制
默认限制 4300 位（三进制、十二进制都受限）；超过时 `parse` 会抛出 `NumeralError`，并且
**库不会修改全局的 `sys.set_int_max_str_digits()`**。调用方可以显式提高/关闭限制：

```python
import sys
sys.set_int_max_str_digits(0)  # 仅应在信任输入规模时这样做
```

对不可信输入，建议用 `max_digits` 在库内限制位数：

```python
base3.parse("1" * 10_000, max_digits=1000)  # NumeralError
```

`validate` / `is_valid` 只检查语法和 `max_digits`，不会触发 `int` 转换。因此一段语法合法的
长数字可能通过 `is_valid`，但在 `parse` 时因 Python 的全局限制而失败。

## 性能说明

- **输出**：三进制一次除 `3**18`（18 位），拆成 3 个 6 位查表组；十二进制一次除
  `12**8`（8 位），拆成 4 个 2 位查表组。避免逐位 `divmod(n, base)` 的 Python 循环。
- **解析**：在 Python 层完成校验和位置错误定位后，交给 C 实现的 `int()`；普通规模下足够快。
- **超大整数**（几十万位以上）：纯 Python 的除法/校验仍有成本，可用 GMP 后端
  （例如 `gmpy2`，本库不强制依赖）。详见 `benchmarks/bench.py`。

运行基准：

```bash
python -m pip install -e .
python benchmarks/bench.py --digits 2000
```

## 开发

```bash
python -m pip install -e ".[dev]"

# 测试（仅标准库 unittest，无测试依赖）
python -m unittest discover -s tests -v

# 代码检查
ruff check .
mypy

# 构建 sdist/wheel
python -m build
```

项目结构：

```text
numradix/
├── src/numradix/       # 库源码（src 布局）
│   ├── _core.py        # 校验、分块格式化、通用接口
│   ├── _errors.py      # NumeralError
│   ├── base3.py        # 三进制专用 API
│   ├── base12.py       # 十二进制专用 API
│   └── py.typed        # PEP 561 类型标记
├── tests/              # unittest 测试
├── benchmarks/         # 微基准脚本
├── docs/SPEC.md        # 规范
├── .github/workflows/  # CI 骨架
├── pyproject.toml
└── CHANGELOG.md
```

## 许可

MIT，见 [LICENSE](LICENSE)。
