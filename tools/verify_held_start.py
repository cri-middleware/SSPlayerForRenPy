#!/usr/bin/env python3
"""Headless check: the events of ``play()``'s start frame wait until playback moves.

The runtime reports the start frame with the first update its clock runs in.
``SSPlayer`` updates on every render, paused or not, so these are what a game
hears; checked here with user data, a signal and audio (``overall/UserData``,
``Signal`` and ``Sound``):

  * ``pause()`` right after ``play()``: nothing while held, the start frame
    once on the first update after ``resume()``;
  * ``stop()`` right after ``play()``: nothing, and the next ``play()``
    reports its own start frame;
  * overrides and track calls made while it waits leave it waiting;
  * a seek or a section set while it waits drops it for the frame it lands on;
  * ``still``, which holds the first frame with a pause, fires nothing until
    resumed;
  * a core rebuilt by ``host_state.restore`` (a load, a rollback) keeps a start
    nobody has heard waiting for the resume, and leaves one that was heard,
    or that a seek replaced, unreported -- a save without the record too.

Plain CPython -- no Ren'Py.

Usage:  python tools/verify_held_start.py
"""

from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_GAME = os.path.join(os.path.dirname(_HERE), "game")
sys.path.insert(0, os.path.join(_GAME, "spritestudio", "python"))

import ss_renpy  # noqa: E402
ss_renpy.bootstrap_paths()

from ss_renpy import host_state, ssruntime  # noqa: E402
from ss_renpy.player import SSInternalPlayer  # noqa: E402
from ss_renpy.resource import RecordingResourceManager, filesystem_pack_reader  # noqa: E402

_PACKS = os.path.join(_GAME, "ss_assets", "overall")
_ANIM = "anime_1"
_DT = 1000.0 / 60.0
# Pack -> a frame with a key of its kind to start on, and a part to override.
# Signal has no key on frame 0, so it starts on its key, as play(start_frame) does.
_CASES = {
    "UserData": (0, "UDAT"),
    "Signal": (10, "head"),
    "Sound": (0, "SE_looped"),
}

_failures = 0


def _fail(msg: str) -> None:
    global _failures
    _failures += 1
    print("    FAIL: " + msg)


def _player(lib, pack):
    path = os.path.join(_PACKS, pack + ".ssab")
    with open(path, "rb") as f:
        data = f.read()
    p = SSInternalPlayer(data, lib=lib,
                         resource_manager=RecordingResourceManager(),
                         pack_reader=filesystem_pack_reader(_PACKS))
    if not p.set_animation(_ANIM):
        raise RuntimeError("%s has no animation %r" % (pack, _ANIM))
    return p


def _play(p, start):
    p.play(start if start else -1.0)


def _heard(p, dts):
    """The frame of every event the updates report, in order."""
    out = []
    for dt in dts:
        out.extend(fe.frame_index for fe in p.update(dt).events)
    return out


# A render that wakes an idle player hands it no time; one that was never
# idle hands it a frame's worth.
_HELD = (0.0, _DT, 0.0, _DT)
# The first update after a resume, then two that move nothing.
_RESUMED = (_DT, 0.0, 0.0)


def check_pause(lib) -> None:
    print("### pause() right after play(): silent while held, once on resume")
    for pack, (start, _part) in _CASES.items():
        p = _player(lib, pack)
        try:
            _play(p, start)
            p.pause()
            got = _heard(p, _HELD)
            if got:
                _fail(f"{pack}: reported {got} while held")
            if not p.start_unreported:
                _fail(f"{pack}: the start reads reported while held")
            p.resume()
            got = _heard(p, _RESUMED)
            if got != [start]:
                _fail(f"{pack}: reported {got} after resume, want [{start}]")
            if p.start_unreported:
                _fail(f"{pack}: the start still reads unreported")
        finally:
            p.close()


def check_stop(lib) -> None:
    print("### stop() right after play(): never reported; the next play() is")
    for pack, (start, _part) in _CASES.items():
        p = _player(lib, pack)
        try:
            _play(p, start)
            p.stop()
            got = _heard(p, _HELD)
            if got:
                _fail(f"{pack}: reported {got} after stop")
            if p.start_unreported:
                _fail(f"{pack}: a stopped start reads unreported")
            p.resume()
            got = _heard(p, _HELD)
            if got:
                _fail(f"{pack}: resume() of a stopped player reported {got}")
            _play(p, start)
            got = _heard(p, _RESUMED)
            if got != [start]:
                _fail(f"{pack}: the next play() reported {got}, want [{start}]")
        finally:
            p.close()


def _waiting_calls(p, part):
    """Overrides and track calls a game may make while the start waits. None
    of them moves track 0's head."""
    return [
        ("visibility override", lambda: p.set_part_visibility_override(part, True)),
        ("color override", lambda: p.set_part_color_override(
            part, (255, 0, 0), priority=ssruntime.PRIORITY_OVERWRITE_ON_NEXT_KEYFRAME)),
        ("track animation", lambda: p.set_track_animation(1, _ANIM)),
        ("track alpha", lambda: p.set_track_alpha(1, 0.5)),
        ("track fade", lambda: p.fade_track(1, 0.2, 200.0)),
        ("track speed", lambda: p.set_track_speed(1, 2.0)),
        ("track frame", lambda: p.set_track_frame(1, 3.0)),
        ("track source", lambda: p.add_track_source(0, _ANIM, 0.5) is not None),
        ("source weight", lambda: p.set_source_weight(p.track_main_source(0), 0.8)),
    ]


def check_calls_while_waiting(lib) -> None:
    print("### overrides and track calls made while it waits leave it waiting")
    for then in ("pause", "stop"):
        for pack, (start, part) in _CASES.items():
            p = _player(lib, pack)
            try:
                _play(p, start)
                getattr(p, then)()
                for what, call in _waiting_calls(p, part):
                    if not call():
                        _fail(f"{pack}: {what} was refused")
                    got = _heard(p, _HELD)
                    if got:
                        _fail(f"{pack}/{then}: reported {got} after the {what}")
                if then == "pause":
                    p.resume()
                    got = _heard(p, _RESUMED)
                    if got != [start]:
                        _fail(f"{pack}: reported {got} after resume, want [{start}]")
            finally:
                p.close()


def check_moved_while_waiting(lib) -> None:
    print("### a seek or a section set while it waits replaces the start")
    pack, (start, _part) = "UserData", _CASES["UserData"]
    for what in ("seek", "section"):
        p = _player(lib, pack)
        try:
            _play(p, start)
            p.pause()
            if what == "seek":
                p.set_frame_no(10)
            else:
                p.set_animation_section(10, 10)
            if p.start_unreported:
                _fail(f"{what}: the start still reads unreported")
            # Reported while paused, as a seek always is.
            got = _heard(p, _HELD)
            if got != [10]:
                _fail(f"{what}: reported {got} while held, want [10]")
            p.resume()
            got = _heard(p, _RESUMED)
            if start in got:
                _fail(f"{what}: the start frame came after resume ({got})")
        finally:
            p.close()


def check_track_zero_laid(lib) -> None:
    print("### an animation laid on track 0 while paused waits as play()'s does")
    for how in ("track animation", "crossfade"):
        p = _player(lib, "UserData")
        try:
            p.play()
            _heard(p, _RESUMED)
            p.pause()
            ok = (p.set_track_animation(0, _ANIM) if how == "track animation"
                  else p.crossfade(0, _ANIM, 100.0))
            if not ok:
                _fail(f"{how}: refused")
                continue
            if not p.start_unreported:
                _fail(f"{how}: the laid start reads reported")
            got = _heard(p, _HELD)
            if got:
                _fail(f"{how}: reported {got} while held")
            p.resume()
            got = _heard(p, _RESUMED)
            if got != [0]:
                _fail(f"{how}: reported {got} after resume, want [0]")
        finally:
            p.close()


def check_still(lib) -> None:
    print("### still: the first frame shows, and its events wait for a resume")
    for pack, (start, _part) in _CASES.items():
        p = _player(lib, pack)
        try:
            host_state.start_initial(p, _ANIM, -1, 1.0,
                                     start_frame=start if start else -1.0,
                                     still=True, pack=pack)
            plan = p.update(0.0)
            # Sound has no part that draws.
            if plan.frame_no != float(start) or (pack != "Sound" and not plan.items):
                _fail(f"{pack}: still drew frame {plan.frame_no} "
                      f"({len(plan.items)} items)")
            got = [fe.frame_index for fe in plan.events] + _heard(p, _HELD)
            if got:
                _fail(f"{pack}: still reported {got}")
            p.resume()
            got = _heard(p, _RESUMED)
            if got != [start]:
                _fail(f"{pack}: reported {got} after resume, want [{start}]")
        finally:
            p.close()


def _restored(lib, pack, saved, record=True):
    """A core rebuilt from what ``SSPlayer`` records of ``saved``."""
    p = _player(lib, pack)
    kwargs = {"start_unreported": saved.start_unreported} if record else {}
    if not host_state.restore(p, _ANIM, 1.0, saved.loop_count, saved.frame_no,
                              host_state.playback_state(saved),
                              remaining=saved.remaining_loops, **kwargs):
        raise RuntimeError("restore refused %s" % pack)
    return p


def check_restore(lib) -> None:
    print("### a restored core keeps a start nobody heard waiting, and only that")
    for pack, (start, _part) in _CASES.items():
        # Saved while the start waited: heard once, after the resume.
        saved = _player(lib, pack)
        _play(saved, start)
        saved.pause()
        _heard(saved, _HELD)
        p = _restored(lib, pack, saved)
        try:
            if p.frame_no != float(start) or not p.is_pausing():
                _fail(f"{pack}: restored on frame {p.frame_no}, "
                      f"pausing={p.is_pausing()}")
            got = _heard(p, _HELD)
            if got:
                _fail(f"{pack}: the restored core reported {got} while held")
            p.resume()
            got = _heard(p, _RESUMED)
            if got != [start]:
                _fail(f"{pack}: reported {got} after a restore and resume, "
                      f"want [{start}]")
        finally:
            p.close()

        # A save from before the record: put back as it always was.
        p = _restored(lib, pack, saved, record=False)
        try:
            p.resume()
            got = _heard(p, _HELD + _RESUMED)
            if got:
                _fail(f"{pack}: a save without the record reported {got}")
        finally:
            p.close()
        saved.close()

        # Saved after the start was heard: not heard again.
        saved = _player(lib, pack)
        _play(saved, start)
        _heard(saved, (0.0,))
        saved.pause()
        p = _restored(lib, pack, saved)
        try:
            p.resume()
            got = _heard(p, _RESUMED)
            if got:
                _fail(f"{pack}: a start already heard was reported again ({got})")
        finally:
            p.close()
            saved.close()

        # Saved playing before the first update: the first update hears it.
        saved = _player(lib, pack)
        _play(saved, start)
        p = _restored(lib, pack, saved)
        try:
            got = _heard(p, _RESUMED)
            if got != [start]:
                _fail(f"{pack}: restored playing, reported {got}, want [{start}]")
        finally:
            p.close()
            saved.close()

    # A seek made while it waited replaced the start; the seek was reported
    # before the save, by the update that drew it.
    saved = _player(lib, "UserData")
    saved.play()
    saved.pause()
    saved.set_frame_no(10)
    if _heard(saved, _HELD) != [10]:
        _fail("seek while waiting: the seek was not reported before the save")
    p = _restored(lib, "UserData", saved)
    try:
        p.resume()
        # No time: frame 10 is the last, and a step on would loop to frame 0.
        got = _heard(p, (0.0, 0.0))
        if got:
            _fail(f"seek while waiting: reported {got} after a restore")
    finally:
        p.close()
        saved.close()


def main() -> int:
    for pack in _CASES:
        path = os.path.join(_PACKS, pack + ".ssab")
        if not os.path.exists(path):
            print(f"SKIP: {path} not found (run scripts/deploy-examples.* first)")
            return 0
    lib = ssruntime.load_library()
    print("== The start frame's events wait until playback moves ==\n")
    for check in (check_pause, check_stop, check_calls_while_waiting,
                  check_moved_while_waiting, check_track_zero_laid, check_still,
                  check_restore):
        check(lib)
    print("\n== RESULT:", "ALL PASS" if not _failures
          else f"{_failures} FAILURE(S)", "==")
    return 1 if _failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
