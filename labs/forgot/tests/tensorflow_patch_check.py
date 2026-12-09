#!/usr/bin/env python3
"""Check the official TensorFlow 2.6.4 CLI source's patched default call path."""
import ast
import contextlib
import io
import sys
from pathlib import Path

source_path = Path(sys.argv[1])
source = source_path.read_text(encoding="utf-8")
module = ast.parse(source, filename=str(source_path))

function = next(
    node for node in module.body
    if isinstance(node, ast.FunctionDef)
    and node.name == "preprocess_input_exprs_arg_string"
)

calls = [
    node for node in ast.walk(module)
    if isinstance(node, ast.Call)
    and isinstance(node.func, ast.Name)
    and node.func.id == "preprocess_input_exprs_arg_string"
]
assert calls, "Expected the CLI to call preprocess_input_exprs_arg_string"
for call in calls:
    assert not any(
        keyword.arg == "safe"
        and isinstance(keyword.value, ast.Constant)
        and keyword.value.value is False
        for keyword in call.keywords
    ), "Patched CLI still explicitly selects unsafe expression evaluation"

namespace = {"ast": ast}
isolated_module = ast.Module(body=[function], type_ignores=[])
exec(compile(ast.fix_missing_locations(isolated_module), str(source_path), "exec"), namespace)

captured = io.StringIO()
try:
    with contextlib.redirect_stdout(captured):
        namespace["preprocess_input_exprs_arg_string"](
            "hello=print('TTP_PATCHED_EXECUTED')"
        )
except RuntimeError:
    pass
else:
    raise AssertionError("Patched CLI default parser accepted an executable expression")

assert "TTP_PATCHED_EXECUTED" not in captured.getvalue(), captured.getvalue()
print("TTP_PATCHED_CLI_NEGATIVE_CONTROL_PASS")
