"""
Koto Studio 2.0 real CPython 3.12 runtime bridge (executed inside Chaquopy on Android).
Features:
- Real UTF-8 stdout/stderr streaming via Kotlin sink callbacks.
- Real interactive input() routed to Kotlin blocking input queue.
- Real multi-file project cwd, isolated per-project site-packages, and env vars injection.
- Android Turtle Canvas shim exposed cleanly as `turtle` (subset, no Tk GUI required).
- Cooperative cancellation via sys.settrace so infinite loops stop cleanly.
- Real traceback formatting on uncaught exceptions.
"""

import builtins
import io
import os
import runpy
import sys
import traceback

import koto_turtle


class _KotoStopExecution(BaseException):
    """Raised internally when the user presses Stop."""


class _StreamingWriter(io.TextIOBase):
    def __init__(self, emit_fn):
        super().__init__()
        self._emit_fn = emit_fn

    def writable(self):
        return True

    def write(self, data):
        if data is None:
            return 0
        text = str(data)
        if text:
            self._emit_fn(text)
        return len(text)

    def flush(self):
        return None


def get_runtime_info():
    return {
        "version": sys.version,
        "executable": sys.executable or "embedded-chaquopy-cpython",
        "platform": sys.platform,
        "implementation": sys.implementation.name,
    }


def _clean_project_modules(project_dir):
    abs_project = os.path.abspath(project_dir)
    to_remove = []
    for mod_name, mod in list(sys.modules.items()):
        mod_file = getattr(mod, "__file__", None)
        if mod_file and os.path.abspath(mod_file).startswith(abs_project):
            to_remove.append(mod_name)
    for mod_name in to_remove:
        sys.modules.pop(mod_name, None)


def run_script(script_path, project_dir, site_packages_dir, args_java_list, sink, env_java_map=None):
    """
    Execute a Python script inside project_dir with isolated site_packages_dir and optional env vars.
    sink must provide:
      - onStdout(text: str)
      - onStderr(text: str)
      - onRequestInput(prompt: str) -> str
      - isCancelled() -> bool
    Returns exit code int (0 = success, 1 = runtime/syntax error, 130 = stopped).
    """
    orig_stdout = sys.stdout
    orig_stderr = sys.stderr
    orig_input = builtins.input
    orig_argv = list(sys.argv)
    orig_cwd = os.getcwd()
    orig_path = list(sys.path)
    orig_trace = sys.gettrace()
    orig_turtle_mod = sys.modules.get("turtle")
    saved_env = {}

    def _trace(frame, event, arg):
        if sink.isCancelled():
            raise _KotoStopExecution("Execution stopped by user")
        return _trace

    def _koto_input(prompt=""):
        if sink.isCancelled():
            raise _KotoStopExecution("Execution stopped by user")
        prompt_text = str(prompt) if prompt is not None else ""
        if prompt_text:
            sink.onStdout(prompt_text)
        value = sink.onRequestInput(prompt_text)
        if sink.isCancelled() or value is None:
            raise _KotoStopExecution("Execution stopped by user")
        return str(value)

    abs_script = os.path.abspath(script_path)
    abs_project = os.path.abspath(project_dir)
    abs_site = os.path.abspath(site_packages_dir) if site_packages_dir else None

    args = [str(a) for a in args_java_list] if args_java_list is not None else []
    script_dir = os.path.dirname(abs_script)

    try:
        sys.stdout = _StreamingWriter(sink.onStdout)
        sys.stderr = _StreamingWriter(sink.onStderr)
        builtins.input = _koto_input
        sys.argv = [abs_script] + args

        # Bind Android Turtle Canvas compatibility shim so basic `import turtle` works without Tk.
        koto_turtle.reset()
        koto_turtle._bind_emitter(sink.onStdout)
        sys.modules["turtle"] = koto_turtle

        # Inject per-configuration environment variables safely.
        if env_java_map is not None:
            for k in env_java_map.keySet():
                key = str(k)
                saved_env[key] = os.environ.get(key)
                os.environ[key] = str(env_java_map.get(k))

        # Isolate module imports per run (supports multi-file edits without stale cache).
        _clean_project_modules(abs_project)

        injected = []
        if abs_site and os.path.isdir(abs_site):
            injected.append(abs_site)
        if abs_project and os.path.isdir(abs_project):
            injected.append(abs_project)
        if script_dir and os.path.isdir(script_dir) and script_dir != abs_project:
            injected.append(script_dir)
        sys.path = injected + [p for p in orig_path if p not in injected]

        if os.path.isdir(abs_project):
            os.chdir(abs_project)

        sys.settrace(_trace)
        runpy.run_path(abs_script, run_name="__main__")
        return 0
    except _KotoStopExecution:
        sys.stderr.write("\n[Выполнение остановлено пользователем]\n")
        return 130
    except SystemExit as exc:
        code = exc.code
        if code is None:
            return 0
        if isinstance(code, int):
            return code
        sys.stderr.write(str(code) + "\n")
        return 1
    except BaseException:
        tb = traceback.format_exc()
        sink.onStderr(tb)
        return 1
    finally:
        sys.settrace(orig_trace)
        koto_turtle._bind_emitter(None)
        if orig_turtle_mod is None:
            sys.modules.pop("turtle", None)
        else:
            sys.modules["turtle"] = orig_turtle_mod
        for key, prev_val in saved_env.items():
            if prev_val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = prev_val
        sys.stdout = orig_stdout
        sys.stderr = orig_stderr
        builtins.input = orig_input
        sys.argv = orig_argv
        sys.path = orig_path
        try:
            os.chdir(orig_cwd)
        except OSError:
            pass
