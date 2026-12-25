"""Check one or all Atlas exercises locally. / 在本地检查一道或全部练习。"""

import argparse
from copy import deepcopy
from math import isclose

if __package__:
    from .cases import TASKS
else:
    from cases import TASKS


def matches(actual, expected):
    """Compare structure and discrete fields exactly, allowing roundoff on real outputs."""
    if type(expected) is float:
        if type(actual) not in (int, float):
            return False
        try:
            return isclose(actual, expected, rel_tol=1e-15, abs_tol=1e-8)
        except OverflowError:
            return False
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, (tuple, list)):
        return len(actual) == len(expected) and all(
            matches(a, b) for a, b in zip(actual, expected)
        )
    return actual == expected


def trial(function, case):
    """Run one trusted local function on fresh inputs. Return a status and observed result."""
    args = deepcopy(case.args)
    try:
        actual = function(*args)
    except NotImplementedError:
        return "todo", "NotImplementedError"
    except Exception as error:
        passed = case.expected is ValueError and isinstance(error, ValueError)
        observed = f"{type(error).__name__} {error}".strip()
    else:
        passed = case.expected is not ValueError and matches(actual, case.expected)
        observed = repr(actual)
    if args != case.args:
        return "mutation", observed
    return ("pass" if passed else "fail"), observed


def solutions(reference):
    """Load one of two fixed modules. A broken starter cannot block the worked solutions."""
    if reference:
        if __package__:
            from . import reference as module
        else:
            import reference as module
    elif __package__:
        from . import starter as module
    else:
        import starter as module
    return module


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("task", nargs="?", choices=tuple(TASKS), help="Task ID / 练习名")
    parser.add_argument("--lang", choices=["en", "zh"], default="en", help="Feedback language / 反馈语言")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="List exercises / 列出练习")
    mode.add_argument("--hint", action="store_true", help="Show one hint for TASK / 查看单题提示")
    mode.add_argument("--reference", action="store_true", help="Check reference.py / 检查参考实现")
    args = parser.parse_args(argv)
    lang = int(args.lang == "zh")

    def text(en, zh):
        return (en, zh)[lang]

    if args.hint:
        if not args.task:
            parser.error(text("Choose one task for --hint.", "使用 --hint 时请指定一道题。"))
        print(args.task, "·", TASKS[args.task].hint[lang])
        return 0

    names = [args.task] if args.task else list(TASKS)
    if args.list:
        for name in names:
            task = TASKS[name]
            print(f"{name:10} {task.title[lang]} · {len(task.cases)} " + text("checks", "项检查"))
        return 0

    source = "reference.py" if args.reference else "starter.py"
    try:
        module = solutions(args.reference)
    except Exception as error:
        print(text("Could not load", "无法加载"), source)
        if isinstance(error, SyntaxError):
            print(text("Line", "行号"), error.lineno, "·", error.msg)
        else:
            print(type(error).__name__, error)
        return 2

    print(text("Checking", "正在检查"), source)
    passed_total = checks = complete = 0
    first_incomplete = None
    for name in names:
        task = TASKS[name]
        count = len(task.cases)
        checks += count
        function = getattr(module, name, None)
        if not callable(function):
            first_incomplete = first_incomplete or name
            print(f"[{text('MISSING', '缺少函数')}] {name} · {source}")
            continue

        results = [trial(function, case) for case in task.cases]
        passed = sum(status == "pass" for status, _ in results)
        passed_total += passed
        if passed < count:
            first_incomplete = first_incomplete or name
        untouched = all(status == "todo" for status, _ in results)
        if passed == count:
            complete += 1
            label = text("PASS", "通过")
        elif untouched:
            label = text("TODO", "待完成")
        else:
            label = text("RETRY", "再试一次")
        print(f"[{label}] {name} · {task.title[lang]} · {passed}/{count}")
        if passed == count or (untouched and not args.task):
            continue

        failed = next(i for i, (status, _) in enumerate(results) if status != "pass")
        status, observed = results[failed]
        case = task.cases[failed]
        expected = text("raise ValueError", "抛出 ValueError") if case.expected is ValueError else repr(case.expected)
        print("  " + text("Case", "用例"), failed + 1, "·", text(case.en, case.zh))
        print("  " + name + "(" + ", ".join(map(repr, case.args)) + ")")
        print("  " + text("Expected", "预期"), expected)
        print("  " + text("Observed", "实际"), observed if len(observed) <= 200 else observed[:200] + "…")
        if status == "mutation":
            print("  " + text("Inputs changed. Keep the original arguments intact.", "输入被修改了。请保留原始参数。"))
        if untouched:
            print("  " + text("Replace the placeholder in starter.py.", "请在 starter.py 中替换占位代码。"))

    print(f"{complete}/{len(names)} " + text("tasks passed", "题通过") +
          f" · {passed_total}/{checks} " + text("checks passed", "项检查通过"))
    if complete < len(names):
        print(text("For a hint, try", "查看提示可运行"), f"python3 practice/coding/check.py {first_incomplete} --hint --lang {args.lang}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
