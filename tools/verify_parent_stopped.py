#!/usr/bin/env python3
"""Headless check: independent Instance/Effect children advance only while the
top-level animation plays.

A slot advances an independent child by whatever elapsed time it is handed and
never looks at the parent, so holding the children is the player's job. Checked
here, on ``overall/Instance.ssab`` and ``overall/Effect.ssab``:

  * paused, stopped and finished: the children hold, every slot is still
    stepped, and the player asks for no redraws;
  * the tick the parent finishes on still reaches the children;
  * a child that finished first does not hold its own sub-tree;
  * track 0 finishing holds the children though another track plays on;
  * a seek and an override made while held are still drawn, and an effect
    shown again while held has its particles;
  * every call that moves the playhead of a paused, stopped or finished
    parent draws the destination, with the children that follow its frame;
  * ``play()`` followed at once by ``pause()`` / ``stop()`` draws the first frame.

Plain CPython — no Ren'Py.

Usage:  python tools/verify_parent_stopped.py
"""

from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_GAME = os.path.join(os.path.dirname(_HERE), "game")
sys.path.insert(0, os.path.join(_GAME, "spritestudio", "python"))

import ss_renpy  # noqa: E402
ss_renpy.bootstrap_paths()

from ss_renpy import ssruntime  # noqa: E402
from ss_renpy.player import SSInternalPlayer  # noqa: E402
from ss_renpy.resource import RecordingResourceManager, filesystem_pack_reader  # noqa: E402

_PACKS = os.path.join(_GAME, "ss_assets", "overall")
_INSTANCE = os.path.join(_PACKS, "Instance.ssab")
_EFFECT = os.path.join(_PACKS, "Effect.ssab")
_ANIM = "anime_1"
_DT = 1000.0 / 60.0
_INDEP = "INDEP_ONLY"

_failures = 0


def _fail(msg: str) -> None:
    global _failures
    _failures += 1
    print("    FAIL: " + msg)


def _player(lib, path, loop=-1):
    with open(path, "rb") as f:
        data = f.read()
    p = SSInternalPlayer(data, lib=lib,
                         resource_manager=RecordingResourceManager(),
                         pack_reader=filesystem_pack_reader(os.path.dirname(path)))
    p.set_loop_count(loop)
    if not p.set_animation(_ANIM):
        raise RuntimeError("%s has no animation %r" % (path, _ANIM))
    p.play()
    return p


def _run(p, ticks):
    for _ in range(ticks):
        plan = p.update(_DT)
    return plan


def _picture(plan):
    """What a frame draws, comparable with ==."""
    return [(tag, item.positions, item.uvs) for tag, item in plan.items]


class _StepLog:
    """The elapsed time each top-level slot is handed, and what each child
    passes on to the slots below it."""

    def __init__(self, p):
        self.p = p
        self.slots = {}      # ("inst" | "fx", slot key) -> dt of this tick
        self.below = {}      # part index -> dt handed to the child's own slots
        rt = p._rt
        inst_step, fx_step = rt.instance_slot_step, rt.effect_slot_step_view

        def step_inst(slot, ev, ctx, frame, dt, looped):
            self.slots["inst", id(slot)] = dt
            return inst_step(slot, ev, ctx, frame, dt, looped)

        def step_fx(slot, ev, frame, dt, *a, **kw):
            self.slots["fx", id(slot)] = dt
            return fx_step(slot, ev, frame, dt, *a, **kw)

        rt.instance_slot_step, rt.effect_slot_step_view = step_inst, step_fx
        for i, ch in p._instances._children.items():
            self._watch(i, ch.sub)

    def _watch(self, i, sub):
        render_at, step_only = sub.render_at, sub.step_slots_only

        def render(frame, looped, dt, *a, **kw):
            self.below[i] = dt
            return render_at(frame, looped, dt, *a, **kw)

        def step(frame, looped, dt, *a, **kw):
            self.below[i] = dt
            return step_only(frame, looped, dt, *a, **kw)

        sub.render_at, sub.step_slots_only = render, step

    def tick(self, dt_ms=_DT):
        self.slots.clear()
        self.below.clear()
        return self.p.update(dt_ms)

    @property
    def want(self):
        return (len(self.p._instances._children)
                + sum(1 for s in self.p._effects._slots.values() if s))


def _independent(p):
    """part index -> child, of the slots on their own clock."""
    return {i: c for i, c in p._instances._children.items()
            if p._rt.instance_slot_is_independent(c.slot)}


def _heads(p):
    return {i: c.sub.frame_no for i, c in _independent(p).items()}


def _check_held(log, what):
    """The next tick steps every slot by no time, moves no child, and leaves
    nothing to redraw for."""
    before = _heads(log.p)
    if not before:
        _fail(f"{what}: no independent child to check")
    log.tick()
    if len(log.slots) != log.want:
        _fail(f"{what}: {len(log.slots)} of {log.want} slots stepped")
    for name, dts in (("slots", log.slots), ("sub-trees", log.below)):
        moved = [dt for dt in dts.values() if dt != 0.0]
        if moved:
            _fail(f"{what}: {len(moved)} {name} were handed time ({moved[0]})")
    if _heads(log.p) != before:
        _fail(f"{what}: an independent child moved")
    if log.p.is_animating():
        _fail(f"{what}: still asks for redraws")


def check_held(lib) -> None:
    for what in ("pause", "stop"):
        print(f"### {what} holds the independent children")
        p = _player(lib, _INSTANCE)
        try:
            log = _StepLog(p)
            for _ in range(20):
                log.tick()
            before = _heads(p)
            log.tick()
            if _heads(p) == before or not p.is_animating():
                _fail("the children do not move while the parent plays")
            getattr(p, what)()
            _check_held(log, what)
            if what == "pause":
                held = _heads(p)
                p.resume()
                log.tick()
                now = _heads(p)
                if now == held or not p.is_animating():
                    _fail("resume did not set the children moving")
                part = p.find_part_index(_INDEP)
                if not 0.0 < now[part] - held[part] < 2.0:
                    _fail(f"{_INDEP} did not carry on from where it was held: "
                          f"{held[part]} -> {now[part]}")
        finally:
            p.close()


def check_finish(lib) -> None:
    print("### the tick the parent finishes on reaches the children, the next does not")
    p = _player(lib, _INSTANCE, loop=1)
    try:
        log = _StepLog(p)
        for _ in range(p.total_frames * 4):
            before = _heads(p)
            if log.tick().finished:
                break
        else:
            _fail("the animation did not finish")
            return
        if set(log.slots.values()) != {_DT / 1000.0}:
            _fail(f"the finishing tick handed {set(log.slots.values())}")
        if _heads(p) == before:
            _fail("no child moved on the finishing tick")
        _check_held(log, "finished")
    finally:
        p.close()


def check_child_finishes_first(lib) -> None:
    print("### a child that finished first still passes the time on")
    p = _player(lib, _INSTANCE)
    try:
        log = _StepLog(p)
        log.tick()
        # No pack here has a finite independent child, so make them finite.
        for c in _independent(p).values():
            c.sub.set_loop_count(1)
        for _ in range(600):
            log.tick()
            done = [i for i, c in _independent(p).items()
                    if c.sub.is_finished()]
            if done:
                break
        else:
            _fail("no independent child finishes while the parent loops")
            return
        log.tick()
        if not all(log.below.get(i, 0.0) > 0.0 for i in done):
            _fail("a finished child held its own sub-tree")
    finally:
        p.close()


def check_mixing(lib) -> None:
    print("### track 0 finishing holds the children though track 1 plays on")
    p = _player(lib, _INSTANCE, loop=1)
    try:
        if not p.set_track_animation(1, _ANIM):
            _fail("could not lay an overlay")
            return
        log = _StepLog(p)
        for _ in range(p.total_frames * 4):
            if log.tick().finished:
                break
        before, head = _heads(p), p.track_frame(1)
        log.tick()
        if p.track_frame(1) == head or not p.is_animating():
            _fail("track 1 stopped with track 0")
        if any(log.slots.values()) or _heads(p) != before:
            _fail("the independent children play on after track 0 finished")
    finally:
        p.close()


def check_seek_while_held(lib) -> None:
    print("### a seek made while held is drawn, and dependent children follow it")
    for what in ("pause", "stop"):
        p = _player(lib, _INSTANCE)
        try:
            log = _StepLog(p)
            for _ in range(20):
                plan = log.tick()
            getattr(p, what)()
            old = _picture(log.tick(0.0))
            indep = _independent(p)
            synced = {i: c.sub.frame_no
                      for i, c in p._instances._children.items() if i not in indep}
            p.set_frame_no(40)
            plan = log.tick()
            if _picture(plan) == old or plan.frame_no != 40.0:
                _fail(f"{what}: the seek was not drawn")
            if all(p._instances._children[i].sub.frame_no == f
                   for i, f in synced.items()):
                _fail(f"{what}: no dependent child followed the seek")
            if any(log.slots.values()):
                _fail(f"{what}: the seek tick handed time to the children")
        finally:
            p.close()


def _synced(p):
    """part index -> frame, of the children that follow the parent's frame."""
    indep = _independent(p)
    return {i: c.sub.frame_no
            for i, c in p._instances._children.items() if i not in indep}


# Each call that moves track 0's head, and the frame it lands on.
_MOVES = (
    ("set_frame_no", lambda p: p.set_frame_no(40), 40),
    ("set_animation_section", lambda p: p.set_animation_section(30, 50), 30),
    ("set_track_frame(0)", lambda p: p.set_track_frame(0, 40), 40),
    ("set_source_frame", lambda p: p.set_source_frame(p.track_main_source(0), 40), 40),
    ("set_track_animation(0)", lambda p: p.set_track_animation(0, _ANIM), 0),
    ("crossfade(0)", lambda p: p.crossfade(0, _ANIM, 100.0), 0),
)


def check_moves_while_held(lib) -> None:
    print("### every move of a held parent's head is drawn, and its synced children follow")
    for what in ("pause", "stop", "finished"):
        for name, move, dest in _MOVES:
            p = _player(lib, _INSTANCE, loop=1 if what == "finished" else -1)
            # The same history and the same move, made while playing: where a
            # slot lands after a jump is the runtime's call, and holding the
            # parent must not change it.
            ref = _player(lib, _INSTANCE) if what != "finished" else None
            try:
                if what == "finished":
                    for _ in range(p.total_frames * 4):
                        if p.update(_DT).finished:
                            break
                    else:
                        _fail("the animation did not finish")
                        continue
                else:
                    _run(p, 20)
                    _run(ref, 20)
                    getattr(p, what)()
                old_picture = _picture(p.update(0.0))
                old = _synced(p)
                # set_frame_no returns nothing; the others False when refused.
                if move(p) is False:
                    _fail(f"{what}/{name}: refused")
                    continue
                # The render the move's redraw brings: an idle player hands it no time.
                plan = p.update(0.0)
                if plan.frame_no != float(dest) or _picture(plan) == old_picture:
                    _fail(f"{what}/{name}: drew frame {plan.frame_no}, want {dest}")
                if _synced(p) == old:
                    _fail(f"{what}/{name}: no synced child moved")
                if ref is not None:
                    move(ref)
                    ref.update(0.0)
                    if _synced(p) != _synced(ref):
                        _fail(f"{what}/{name}: the synced children are not "
                              f"where a playing parent puts them")
            finally:
                p.close()
                if ref is not None:
                    ref.close()


def check_first_frame(lib) -> None:
    print("### play() then pause() / stop() at once draws the first frame")
    for path in (_INSTANCE, _EFFECT):
        for then in ("pause", "stop"):
            for ticks in (0, 25):
                p = _player(lib, path)
                ref = _player(lib, path)
                try:
                    want = _picture(ref.update(0.0))
                    if ticks:
                        away = _picture(_run(p, ticks))
                        if away == want:
                            _fail("the mid-animation frame equals the first one")
                    p.play()
                    getattr(p, then)()
                    # No time on the render that wakes an idle player, and the
                    # frame's worth on one that was never idle.
                    for dt in (0.0, _DT):
                        plan = p.update(dt)
                        if not plan.items or _picture(plan) != want:
                            _fail(f"{os.path.basename(path)}: play()+{then}() "
                                  f"after {ticks} ticks is not the first frame")
                finally:
                    p.close()
                    ref.close()


def check_effect_held(lib) -> None:
    print("### effects hold with the parent, and one shown again has its particles")
    fx = lambda plan: [x for x in _picture(plan) if x[0] == "fx"]
    for what in ("pause", "stop"):
        p = _player(lib, _EFFECT)
        ref = _player(lib, _EFFECT)
        try:
            names = [p.meta.parts()[i].name for i in p._effects.part_indices()]
            _run(p, 10)
            for n in names:
                p.set_part_visibility_override(n, True)
            if fx(_run(p, 10)):
                _fail("the override did not hide the effects")
            want = fx(_run(ref, 20))
            if not want:
                _fail("the reference draws no particles")
            getattr(p, what)()
            _run(p, 10)
            for n in names:
                p.clear_part_visibility_override(n)
            shown = fx(p.update(_DT))
            if shown != want:
                _fail(f"{what}: shown again, the effects draw {len(shown)} "
                      f"batches, not the {len(want)} they had when held")
            if fx(_run(p, 10)) != want:
                _fail(f"{what}: the particles kept moving")
            if p.is_animating():
                _fail(f"{what}: still asks for redraws")
        finally:
            p.close()
            ref.close()


def main() -> int:
    for path in (_INSTANCE, _EFFECT):
        if not os.path.exists(path):
            print(f"SKIP: {path} not found (run scripts/deploy-examples.* first)")
            return 0
    lib = ssruntime.load_library()
    print("== Independent children follow the parent's play state ==\n")
    for check in (check_held, check_finish, check_child_finishes_first,
                  check_mixing, check_seek_while_held, check_moves_while_held,
                  check_first_frame,
                  check_effect_held):
        check(lib)
    print("\n== RESULT:", "ALL PASS" if not _failures
          else f"{_failures} FAILURE(S)", "==")
    return 1 if _failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
