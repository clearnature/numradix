# numradix 规范（0.1）

本规范定义 `numradix` 0.1.x 对外承诺的行为。任何不兼容的语义变化都必须提升主版本号。

## 1. 范围

- **标准三进制**：基数 3，数字 0、1、2。
- **标准十二进制**：基数 12，数字 0–9，`A`/`a` = 10，`B`/`b` = 11；可选 Unicode
  数字 `↊`（U+218A）= 10，`↋`（U+218B）= 11。
- **通用接口**：基数 2–36，数字 0–9 和 A–Z（输入不区分大小写）。
- **不在范围**：平衡三进制（-1/0/1）、Python 字面量语法、内置 `format()` 扩展、
  自定义进制前缀（如 `0t` / `0z`）、有理数或浮点数表示。

库中的值始终是 Python 内置 `int`。所有函数都是纯函数，不修改全局解释器状态。

## 2. 输入文法

设 `ws` 为任意 Unicode 空白字符（由 `str.strip()` 判定）。

### 2.1 严格模式（`strict=True`，默认）

```text
numeral       ::= [ "+" | "-" ] digit+
base3-digit   ::= "0" | "1" | "2"
base12-digit  ::= "0" | ... | "9" | "A" | "a" | "B" | "b"
generic-digit ::= 适用于 2 <= base <= 36 的数字字符（不区分大小写）
```

- 不允许空白、下划线或前导词缀。
- 前导零允许，例如 `"00012"` 等价于 `"12"`。
- `+` 只作为输入符号，规范输出从不带 `+`。
- `-0`、`+0` 解析为整数 `0`，输出为 `"0"`。
- 仅当 `allow_unicode_digits=True` 且基数为 12 时，`↊` / `↋` 被接受。

### 2.2 宽松模式（`strict=False`）

1. 首先去掉输入首尾的 Unicode 空白；若去掉后为空串，抛出 `NumeralError`。
2. 可选符号 `+` / `-` 必须位于剩余字符串开头。
3. 允许单个 `_` 出现在两个数字之间：
   - 不允许开头/结尾下划线；
   - 不允许连续下划线 `__`；
   - 不允许紧邻符号或空白。
4. 内部空白仍然非法（例如 `"1 2"` 非法）。
5. 其他规则与严格模式相同。

错误位置的 `position` 始终是相对于**原始输入字符串**的零基索引；宽松模式剥离首部空白时
已补偿偏移。

## 3. 数字表

| 值 | 三进制 | 十二进制（默认） | 十二进制（Unicode） |
|---:|---|---|---|
| 0–9 | 0–9 | 0–9 | 0–9 |
| 10 | — | A / a | ↊ |
| 11 | — | B / b | ↋ |

解析输入时，十二进制的 `A/B` 不区分大小写；Unicode 数字仅在显式允许时接受，且不因
`upper` 参数改变。输出时 ASCII 默认大写；`upper=False` 输出小写；`unicode_digits=True`
输出 `↊/↋`，并忽略 `upper`。

## 4. 格式化

```text
format(value, *, ... ) -> str
```

- 值为 0 时输出 `"0"`（不带符号）。
- 负数前加 `"-"`；正数不加 `"+"`。
- 去除所有无意义前导零。
- 规范输出不分隔数字（分组仅用于显示）。
- `group` 为非负整数：`group > 0` 时从最右侧开始每 `group` 位插入 `sep`，符号在分组之外。
  `group=0` 表示不分组。`sep` 必须是非空字符串（仅在 `group > 0` 时要求非空）。
- 三进制按 18 位分块计算，十二进制按 8 位分块计算；分块不影响输出语义。
- `upper` / `unicode_digits` 必须为 `bool`。
- `unicode_digits=True` 只允许基数为 12；其他基数抛出 `ValueError`。
- `format` 不对输出长度设限，但极大整数会消耗相应的时间和内存。

## 5. 解析和限制

1. 先进行完整语法校验，再调用 `int(prepared, base)`。
2. 若设置 `max_digits`，它是大于等于 1 的整数；只计数字字符，不计符号、空白和下划线。
   超过限制时抛出 `NumeralError`，其 `position` 指向第一个超限数字（`digit` 为该字符）。
3. `parse` 不修改 `sys.set_int_max_str_digits()`。如果 CPython 拒绝该长度的非二进制进制
   转换，`parse` 抛出 `NumeralError`（由 `int()` 的 `ValueError` 包装而来，`position=None`）。
4. `validate` 与 `is_valid` 只检查语法和 `max_digits`，不进行 `int()` 转换，因此不受
   CPython 全局位数限制影响。

## 6. 错误语义

公开函数应抛出：

| 情况 | 异常 |
|---|---|
| 输入数字语法非法、空串、仅符号、下划线位置非法、超过 `max_digits` | `NumeralError`（继承 `ValueError`） |
| `parse` 因 CPython `int_max_str_digits` 限制失败 | `NumeralError` |
| `text` 不是 `str`；`base` 不是整数或为 `bool`；布尔选项不是 `bool`；`max_digits`/`group` 类型错误；`sep` 不是 `str`；`value` 不支持 `__index__` | `TypeError` |
| 基数不在 2–36；`max_digits < 1`；`group < 0`；分组时 `sep == ""`；对非 12 进制请求 Unicode 选项 | `ValueError` |
| `is_valid` 遇到非法数字 | 返回 `False` |
| `is_valid` 遇到上面的类型/选项错误 | 原样抛出 |

`NumeralError` 属性：

- `position: int | None`：首个错误字符在原始输入中的零基位置；若能定位；
- `digit: str | None`：导致错误的字符（如非法数字）；无对应字符时为 `None`。

## 7. 兼容性

- Python 要求：`>=3.10`。
- 公共 API 位于 `numradix`、`numradix.base3`、`numradix.base12` 的 `__all__` 中。
- 公共常量和函数一旦在稳定版本发布，移除或改变语义需要主版本升级。
- 内部模块 `_core`、`_errors` 不构成公共 API 承诺（`NumeralError` 通过顶层导出）。
