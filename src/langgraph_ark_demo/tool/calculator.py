from __future__ import annotations

import ast
import math
import operator as operator_module
from typing import Any

from langchain_core.tools import tool

_SAFE_BUILTINS: dict[str, Any] = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "sum": sum,
}

_ALLOWED_CALL_NAMES: set[str] = {
    "abs",
    "round",
    "min",
    "max",
    "sum",
}

_ALLOWED_MATH_ATTRS: set[str] = {
    "pi",
    "e",
    "sqrt",
    "log",
    "log10",
    "exp",
    "sin",
    "cos",
    "tan",
    "asin",
    "acos",
    "atan",
    "floor",
    "ceil",
}

_ALLOWED_OPERATOR_ATTRS: set[str] = {
    "add",
    "sub",
    "mul",
    "truediv",
    "floordiv",
    "mod",
    "pow",
    "neg",
    "pos",
}

_DISALLOWED_NODES: tuple[type[ast.AST], ...] = tuple(
    n
    for n in (
        ast.Import,
        ast.ImportFrom,
        ast.Global,
        ast.Nonlocal,
        ast.Lambda,
        ast.FunctionDef,
        ast.AsyncFunctionDef,
        ast.ClassDef,
        ast.With,
        ast.AsyncWith,
        ast.Try,
        ast.Raise,
        ast.For,
        ast.AsyncFor,
        ast.While,
        getattr(ast, "Match", None),
        ast.Await,
        ast.Yield,
        ast.YieldFrom,
        ast.Delete,
    )
    if n is not None
)


def _validate_python_calc_tree(tree: ast.AST) -> None:
    node_count = 0
    for node in ast.walk(tree):
        node_count += 1
        if node_count > 400:
            raise ValueError("代码过于复杂")

        if isinstance(node, _DISALLOWED_NODES):
            raise ValueError(f"不允许的语法: {type(node).__name__}")

        if isinstance(node, ast.Attribute):
            if not (
                isinstance(node.value, ast.Name)
                and node.value.id in {"math", "op", "operator"}
            ):
                raise ValueError("不允许任意属性访问")
            if node.value.id == "math":
                if node.attr not in _ALLOWED_MATH_ATTRS:
                    raise ValueError(f"不允许的 math 属性: {node.attr}")
            else:
                if node.attr not in _ALLOWED_OPERATOR_ATTRS:
                    raise ValueError(f"不允许的 operator 属性: {node.attr}")

        if isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Name):
                if fn.id not in _ALLOWED_CALL_NAMES:
                    raise ValueError(f"不允许的函数调用: {fn.id}")
            elif isinstance(fn, ast.Attribute):
                if not (
                    isinstance(fn.value, ast.Name)
                    and fn.value.id in {"math", "op", "operator"}
                ):
                    raise ValueError("只允许调用 math.xxx 或 operator/op.xxx")
                if fn.value.id == "math":
                    if fn.attr not in _ALLOWED_MATH_ATTRS:
                        raise ValueError(f"不允许的 math 函数: {fn.attr}")
                else:
                    if fn.attr not in _ALLOWED_OPERATOR_ATTRS:
                        raise ValueError(f"不允许的 operator 函数: {fn.attr}")
            else:
                raise ValueError("不允许的调用形式")


def _to_result_assign(tree: ast.Module) -> ast.Module:
    if not tree.body:
        return tree
    last = tree.body[-1]
    if isinstance(last, ast.Expr):
        tree.body[-1] = ast.Assign(
            targets=[ast.Name(id="__result__", ctx=ast.Store())],
            value=last.value,
        )
        ast.fix_missing_locations(tree)
    return tree


@tool
def calculator(code: str) -> str:
    """执行受限 Python 表达式/代码并返回结果。"""
    src = (code or "").strip()
    if not src:
        return "代码为空"
    try:
        tree = ast.parse(src, mode="exec")
        _validate_python_calc_tree(tree)
        tree = _to_result_assign(tree)
        compiled = compile(tree, "<calculator>", "exec")

        g: dict[str, Any] = {
            "__builtins__": _SAFE_BUILTINS,
            "math": math,
            "op": operator_module,
            "operator": operator_module,
        }
        l: dict[str, Any] = {}
        exec(compiled, g, l)

        if "__result__" in l:
            return str(l["__result__"])
        if "result" in l:
            return str(l["result"])
        return "未找到结果，请让最后一行是表达式，或赋值给 result"
    except Exception as e:
        return f"计算失败: {e}"
