"""Generates the real Chaquopy Python runner bridge script (koto_runner.py) and Android Turtle Canvas shim (koto_turtle.py)."""


def get_python_runtime_assets():
    turtle_shim_py = '''"""
Koto Studio Android Turtle Canvas compatibility shim.
Implements a lightweight pure-Python subset of the standard `turtle` module
without requiring Tcl/Tk windows (which are unavailable on Android).

Supported: forward/fd, backward/bk/back, left/lt, right/rt,
penup/pu/up, pendown/pd/down, color, pencolor, fillcolor,
begin_fill, end_fill, pensize/width, circle, goto/setpos/setposition,
setx, sety, home, setheading/seth, heading, position/pos, xcor, ycor,
speed, dot, clear, reset, bgcolor, hideturtle, showturtle, done, mainloop,
Turtle, Screen.
"""

import json
import math

_PREFIX = "__KOTO_TURTLE__:"
_emit = None


def _bind_emitter(fn):
    global _emit
    _emit = fn


def _send(payload):
    if _emit is not None:
        _emit(_PREFIX + json.dumps(payload, separators=(",", ":")) + "\\n")


def _normalize_color(c):
    if isinstance(c, (tuple, list)) and len(c) == 3:
        r, g, b = c
        if max(r, g, b) <= 1:
            r, g, b = int(r * 255), int(g * 255), int(b * 255)
        return f"#{int(r):02x}{int(g):02x}{int(b):02x}"
    return str(c)


class Turtle:
    def __init__(self):
        self._x = 0.0
        self._y = 0.0
        self._heading = 0.0
        self._pen = True
        self._pencolor = "#79B8FF"
        self._fillcolor = "#79B8FF"
        self._width = 2.0
        self._filling = False
        self._fill_points = []

    def _move_to(self, nx, ny):
        ox, oy = self._x, self._y
        self._x = float(nx)
        self._y = float(ny)
        if self._filling:
            self._fill_points.extend([round(self._x, 2), round(self._y, 2)])
        if self._pen:
            _send({
                "op": "line",
                "x1": round(ox, 2),
                "y1": round(oy, 2),
                "x2": round(self._x, 2),
                "y2": round(self._y, 2),
                "heading": round(self._heading, 2),
                "color": self._pencolor,
                "width": round(self._width, 2),
            })
        else:
            _send({
                "op": "move",
                "x2": round(self._x, 2),
                "y2": round(self._y, 2),
                "heading": round(self._heading, 2),
            })

    def forward(self, distance):
        rad = math.radians(self._heading)
        self._move_to(self._x + math.cos(rad) * distance, self._y + math.sin(rad) * distance)

    fd = forward

    def backward(self, distance):
        self.forward(-distance)

    bk = backward
    back = backward

    def left(self, angle):
        self._heading = (self._heading + float(angle)) % 360.0

    lt = left

    def right(self, angle):
        self._heading = (self._heading - float(angle)) % 360.0

    rt = right

    def penup(self):
        self._pen = False

    pu = penup
    up = penup

    def pendown(self):
        self._pen = True

    pd = pendown
    down = pendown

    def pensize(self, width=None):
        if width is None:
            return self._width
        self._width = max(1.0, float(width))

    width = pensize

    def pencolor(self, *args):
        if not args:
            return self._pencolor
        if len(args) == 3:
            self._pencolor = _normalize_color(args)
        else:
            self._pencolor = _normalize_color(args[0])

    def fillcolor(self, *args):
        if not args:
            return self._fillcolor
        if len(args) == 3:
            self._fillcolor = _normalize_color(args)
        else:
            self._fillcolor = _normalize_color(args[0])

    def color(self, *args):
        if not args:
            return (self._pencolor, self._fillcolor)
        if len(args) == 1:
            c = _normalize_color(args[0])
            self._pencolor = c
            self._fillcolor = c
        elif len(args) == 2:
            self._pencolor = _normalize_color(args[0])
            self._fillcolor = _normalize_color(args[1])
        elif len(args) == 3:
            c = _normalize_color(args)
            self._pencolor = c
            self._fillcolor = c

    def begin_fill(self):
        self._filling = True
        self._fill_points = [round(self._x, 2), round(self._y, 2)]

    def end_fill(self):
        if self._filling and len(self._fill_points) >= 6:
            _send({
                "op": "fill",
                "color": self._fillcolor,
                "points": self._fill_points,
            })
        self._filling = False
        self._fill_points = []

    def goto(self, x, y=None):
        if y is None and isinstance(x, (tuple, list)):
            self._move_to(x[0], x[1])
        else:
            self._move_to(x, y if y is not None else 0.0)

    setpos = goto
    setposition = goto

    def setx(self, x):
        self._move_to(x, self._y)

    def sety(self, y):
        self._move_to(self._x, y)

    def home(self):
        self._heading = 0.0
        self._move_to(0.0, 0.0)

    def setheading(self, to_angle):
        self._heading = float(to_angle) % 360.0

    seth = setheading

    def heading(self):
        return self._heading

    def position(self):
        return (self._x, self._y)

    pos = position

    def xcor(self):
        return self._x

    def ycor(self):
        return self._y

    def circle(self, radius, extent=360, steps=None):
        r = float(radius)
        ext = float(extent)
        n = int(steps) if steps else max(12, min(72, int(abs(ext) / 8)))
        step_angle = ext / n
        step_len = 2.0 * abs(r) * math.sin(math.radians(abs(step_angle) / 2.0))
        turn = step_angle if r >= 0 else -step_angle
        for _ in range(n):
            self.left(turn / 2.0)
            self.forward(step_len)
            self.left(turn / 2.0)

    def dot(self, size=None, *color):
        w = float(size) if size is not None else max(self._width + 4.0, self._width * 2.0)
        c = self._pencolor
        if color:
            c = _normalize_color(color if len(color) == 3 else color[0])
        _send({
            "op": "dot",
            "x1": round(self._x, 2),
            "y1": round(self._y, 2),
            "width": round(w, 2),
            "color": c,
        })

    def speed(self, speed=None):
        return 0

    def hideturtle(self):
        pass

    ht = hideturtle

    def showturtle(self):
        pass

    st = showturtle

    def clear(self):
        _send({"op": "clear"})

    def reset(self):
        self.__init__()
        _send({"op": "clear"})


class Screen:
    def bgcolor(self, *args):
        if args:
            c = _normalize_color(args if len(args) == 3 else args[0])
            _send({"op": "bgcolor", "color": c})

    def title(self, title_str):
        pass

    def setup(self, width=None, height=None, startx=None, starty=None):
        pass

    def exitonclick(self):
        pass

    def mainloop(self):
        pass


_default_turtle = Turtle()
_default_screen = Screen()

forward = _default_turtle.forward
fd = _default_turtle.fd
backward = _default_turtle.backward
bk = _default_turtle.bk
back = _default_turtle.back
left = _default_turtle.left
lt = _default_turtle.lt
right = _default_turtle.right
rt = _default_turtle.rt
penup = _default_turtle.penup
pu = _default_turtle.pu
up = _default_turtle.up
pendown = _default_turtle.pendown
pd = _default_turtle.pd
down = _default_turtle.down
pensize = _default_turtle.pensize
width = _default_turtle.width
pencolor = _default_turtle.pencolor
fillcolor = _default_turtle.fillcolor
color = _default_turtle.color
begin_fill = _default_turtle.begin_fill
end_fill = _default_turtle.end_fill
goto = _default_turtle.goto
setpos = _default_turtle.setpos
setposition = _default_turtle.setposition
setx = _default_turtle.setx
sety = _default_turtle.sety
home = _default_turtle.home
setheading = _default_turtle.setheading
seth = _default_turtle.seth
heading = _default_turtle.heading
position = _default_turtle.position
pos = _default_turtle.pos
xcor = _default_turtle.xcor
ycor = _default_turtle.ycor
circle = _default_turtle.circle
dot = _default_turtle.dot
speed = _default_turtle.speed
hideturtle = _default_turtle.hideturtle
ht = _default_turtle.ht
showturtle = _default_turtle.showturtle
st = _default_turtle.st
clear = _default_turtle.clear
reset = _default_turtle.reset
bgcolor = _default_screen.bgcolor
title = _default_screen.title
setup = _default_screen.setup
exitonclick = _default_screen.exitonclick


def done():
    pass


def mainloop():
    pass
'''

    runner_py = '''"""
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
        sys.stderr.write("\\n[Выполнение остановлено пользователем]\\n")
        return 130
    except SystemExit as exc:
        code = exc.code
        if code is None:
            return 0
        if isinstance(code, int):
            return code
        sys.stderr.write(str(code) + "\\n")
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
'''
    return {
        "app/src/main/python/koto_runner.py": runner_py,
        "app/src/main/python/koto_turtle.py": turtle_shim_py,
    }
