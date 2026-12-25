# ▶️ Usage Guide

This guide goes from showing an animation in a scene to standing images, talking characters, screens, effects and event callbacks.

> [!NOTE]
> SpriteStudio's own terms, such as part, cellmap, animation pack, label, user data and signal, are explained in the [glossary](https://cri-middleware.github.io/SpriteStudio-Docs/sdk/glossary/#-authoring---spritestudio-side) of the SpriteStudio Docs portal.

---

## 1. Showing It in a Scene (`show`)
Every converted pack — one `.ssab` for each animation file (`.ssae`) of your project — is already an image, the way Ren'Py makes one of every file under `images/`: `ss_assets/Ringo/Ringo.ssab` shows with `show ringo`, and each of its animations is an attribute — `show ringo wait1`. The Interactive Director (**D** in developer mode) lists these images with their animations, and picking another animation there replaces the one shown.

```renpy
label start:
    show ringo wait1
```

> [!TIP]
> Not sure which pack or animation to use? Open the **SpriteStudio Browser** with **Shift+B** in developer mode to browse every `.ssab`, preview animations live, and copy a ready-to-paste snippet. See the **SpriteStudio Browser** section (§10) below.

### Standing Images (`image` statement and Character integration)
By combining it with Ren'Py's `image` statement, it functions powerfully as a **character standing image** (tachie) in visual novels. Using the `aliases` argument, you can link Ren'Py attribute names to SpriteStudio animation names.

```renpy
# Character definition (specify the .ssab path)
image ringo = SSPlayer(
    "ss_assets/Ringo/Ringo.ssab",
    aliases={
        "idle": "wait1",    # When 'idle' is called, play the 'wait1' animation
        "happy": "joy",
        "walk": "walk",
        "attack": ["attack1", "wait1"] # Pass a list to play them sequentially!
    }
)

define r = Character("Ringo", image="ringo")

label start:
    # Show default standing image (idle animation) at the bottom centre
    show ringo idle

    r happy "The animation switches just by changing the attribute!"

    # Make them walk by combining with Transform
    show ringo walk at left
    with move

    r attack "Attack! (It automatically returns to wait1 when attack1 ends)"
```

Name several attributes to play them in turn, as a list in `aliases` does: `show ringo attack1 wait1` plays attack1 once, then wait1 under the player's `loop`. Add `still` to stop instead: `show ringo dead still` plays dead once and stays on its last frame, and `show ringo still` holds the first frame of the animation the image starts on, its user data, signals and sounds waiting until `ss_resume()`. A pack with its own `still` animation or alias plays that instead. In the Interactive Director, `still` toggles on and off without replacing the animation shown.

> [!NOTE]
> **Keep the attributes on the `SSPlayer` image, and scale or place it when you show it.** An image defined with an ATL block or `At()` around the player is a Transform, and a Transform takes no attributes — Ren'Py's rule, not this player's — so `show ringo happy` on such an image fails in developer mode and is ignored in a release. Put the transform on the show instead, `show ringo happy at half`, or on every show of the tag that has no `at` with Ren'Py's `config.tag_transform`:
>
> ```renpy
> transform half:
>     zoom 0.5
>
> init python:
>     config.tag_transform["ringo"] = half
> ```

### Even Easier: Talking Character (`SSCharacter`)
Using `SSCharacter`, you can define a "living character" in one line that **automatically switches to 'talk' while speaking, and 'idle' when stopped**. This prepares the `image` declaration, `Character` definition, and lip-sync synchronization all at once, removing the need for line-by-line Python.

```renpy
# Register image + Character + lip-sync linked definition (tag is .ssab stem = "ringo")
define ringo = SSCharacter(
    "ss_assets/Ringo/Ringo.ssab",
    talk="joy",      # Animation to play while speaking (Ringo has no "talk", so "joy" here)
    idle="wait1",    # Animation name when silent
)

label start:
    show ringo            # Show with tag "ringo"
    ringo "Hi. It stays on 'talk' while speaking, and returns to 'idle' when finished."
```

- The image tag is the lowercased file stem of the `.ssab` (e.g., `"ringo"`). You can override it with `tag=`. `SSCharacter` registers that image itself, so use it in place of an `image ringo` statement, not beside it.
- The name shown is the file stem (`Ringo`); `who=` gives another. Other keyword arguments go to `Character` (`who_color=`, say).
- You can also pass `aliases=` (for emotions, etc.) and `size=` (see [Size and Placement](#size-and-placement)).
- By default the talk animation starts when the line appears (`show_done`) and plays until the line is dismissed (`end`). For lip-sync that stops when the text finishes typing, pass `stop=("slow_done", "end")`. `start` / `stop` take Character callback event names.

> [!NOTE]
> While a line is spoken, `talk` replaces the attribute the sprite was showing, so an emotion such as `show ringo happy` is not visible during the line; it comes back when the line ends. There is no per-emotion talk animation.

### Image Names
How a converted pack becomes the image `show` uses:

- The tag is the file name, lowercased, with anything a `show` statement cannot spell (a space, a bracket) turned into `_`: `BG art w pink.ssab` is `bg_art_w_pink`. The packs are the ones the SpriteStudio Browser lists — under `ss_assets/` and the Auto Importer's `ss_output_dir`.
- A tag the game already defines — an `image` statement, an `SSCharacter`, a file under `images/` — is left alone, so the definitions above take over as soon as you write one. Of two packs that spell one tag, the first in path order has it.
- `define ss_auto_images = False` turns these images off.

---

## 2. Placing It in a Screen (`SSPlayer`)
In a screen, `add` an `SSPlayer` — the same object the images above are made of.

```renpy
screen demo():
    # The first argument is the path to the .ssab (relative to game/)
    add SSPlayer("ss_assets/Ringo/Ringo.ssab") xalign 0.5 yalign 0.5
```

A screen runs again on every interaction, and keeps the player it is showing for as long as the arguments stay the same, so the animation plays on from line to line. Change an argument — `animation=` from a screen variable, say — and the screen gets a new player that starts from the top.

A player you keep in a variable is the one on screen: after `default ringo = SSPlayer(...)`, `add ringo` in a screen and `show expression ringo` both show that player, so `ringo.ss_*` calls — overrides, attachments, `ss_set_animation()` — reach what is drawn. Placed in several spots at once (two tags, or the particles of a `SnowBlossom`), it draws the same frame in each.

### Basic Parameters
- **1st Argument**: The path to the `.ssab` to play (relative to `game/`, e.g. `"ss_assets/Ringo/Ringo.ssab"`). Because the `.ssab` and its textures and external instance packs live together, this is enough to resolve the related resources. **You can also load an `.ssab` from an `.rpa` archive** (via the Ren'Py loader).
- **`animation` (Optional)**: The name of the animation to play initially. If omitted, the first animation in the data is played. A list plays its animations in turn — a *sequence* — as several attributes do, and `loop` then counts the last one. **If you pass a non-existent name, it will result in an error** (with a list of valid animation names) on the first display. Lint (`renpy.sh . lint`, or **Check Script (Lint)** in the launcher) reports it before that for a player in an `image` or a `define`, along with a `.ssab` path that does not load and an image attribute that names no animation.
- **`loop` (Optional)**: Playback count. `-1` (default) for infinite loop, `1` for a single play, `N` for N plays. `0` is a synonym for `-1` (infinite), not "do not play".
- **`speed` (Optional)**: Playback speed multiplier (default `1.0`).
- **`size` (Optional)**: A `(w, h)` box (or a single number for a square) to use in place of the canvas, with the animation's origin at the box's centre. You rarely need it — see below.

### Size and Placement
Without `size`, a player is the size of the **canvas the animation was authored on** in SpriteStudio, with the animation's origin where the canvas's pivot puts it — the frame a PNG export of that animation would have. So it lays out like any image: `xalign` / `xpos`, `at left` / `at right` and Ren'Py's default bottom-centre placement all work, and a character authored standing on the bottom edge of its canvas stands wherever its `ypos` puts it.

- The size comes from the animation the player **starts** on and stays when the animation changes — through `ss_set_animation()` or an image attribute such as `show ringo dead` — so a sprite does not move when you switch it, even to an animation authored on a wider canvas. Whatever an animation draws outside that box is still drawn.
- To fit an animation into a box of your own, use Ren'Py's `fit` transform property. `scale-down` shrinks a canvas that is too big and leaves a smaller one alone:

```renpy
add SSPlayer("ss_assets/Ringo/Ringo.ssab") fit "scale-down" xysize (400, 300) xalign 0.5 yalign 1.0
```

---

## 3. Using as Effects (Loop Count Control)
For animations like magic explosions or hit effects that play once and end, you can restrict the playback count with the `loop` argument.

```renpy
image hit_effect = SSPlayer(
    "ss_assets/ParticleEffect/e038.ssab",
    animation="hit",
    loop=1 # Play once, then hold the last frame (the image stays shown until you hide it)
)

label battle:
    # Show the effect at a specific position matching the attack. This effect
    # was authored around the centre of its canvas, so xcenter / ycenter place it.
    show hit_effect:
        xcenter 490 ycenter 410
    "KABOOM!"
```

---

## 4. Dynamic Control from Python
You can switch animations directly from Python (scripts) or retrieve information depending on the game logic. The calls go to a player you keep in a variable and show yourself — `show ringo` shows a copy of the image, which no call reaches. The samples from here on call that player `ringo`:

```renpy
default ringo = SSPlayer("ss_assets/Ringo/Ringo.ssab")

label start:
    show expression ringo as ringo

    # Get a list of all included animation names
    $ anim_names = ringo.ss_animation_names()

    # Get the currently playing animation name
    $ current_anim = ringo.ss_get_current_animation()

    # Switch to an arbitrary animation (switch + cue -> play)
    $ ringo.ss_play("run")
```

Switch it with these calls rather than `show ringo walk`: an attribute shows the image `ringo` in its place, and the player you kept leaves the screen.

- **Separation of Switching and Playback**: `ss_set_animation("run")` only switches to the animation and cues it on its first frame; a player that was playing stops there. `ss_play()` starts the playback. Naming the animation already set changes nothing: it carries on from where it is, and `ss_play()` is what starts it over.
- **Switching is cheap**: everything the `.ssab` needs — textures included — is loaded in one go when the sprite is first shown, so `ss_set_animation()` is light enough to call every frame (there is no per-animation loading).
- **Playback Control**: `ss_pause()` / `ss_resume()` / `ss_stop()` (the playhead **stays where it stands** — `ss_stop()` does not rewind; `ss_play()` is what returns to the head), frame control `ss_set_frame_no()` / `ss_get_frame_no()`, speed `ss_set_speed_scale()`, and looping `ss_set_loop_count()` are available. The loop count is the player's setting, like the speed: it stays across `ss_set_animation()`, so the animation you switch to plays that many times too (until then it is the constructor's `loop`). Only a pending sequence is the exception — switching drops it, and the count goes back to the constructor's `loop`.
- **Independent parts hold with the player**: an Instance or Effect part set to play independently in SpriteStudio runs on its own time only while the player plays. It holds while the player is paused, stopped or finished, as in SpriteStudio's preview; `ss_resume()` carries it on and `ss_play()` starts it over. How far it has run is not saved: after a load it is back at its start, and stays there if the player was paused, stopped or finished. For particles that outlive a one-shot animation, make the animation long enough to hold them, or show them in a player of their own.
- **Playback Section**: `ss_set_animation_section(start, end)` plays only frames `start` to `end` of the current animation, both included, so a section whose ends are the same frame — the last one included — plays that frame. An end outside the animation, such as `-1`, is the animation's edge on that side. An end before the start, both inside the animation, is refused: the call returns `False`, and the section and the playhead stay as they were. `ss_start_frame()` / `ss_end_frame()` read the section back. It belongs to the current animation: the next `ss_set_animation()`, a sequence moving on or a crossfade on track 0 plays the whole of the new one. A loaded save puts it back.
- **Section by Label**: `ss_set_animation_section_by_label(start_label, end_label, start_offset=0, end_offset=0)` sets the same section with its ends named by [labels](https://cri-middleware.github.io/SpriteStudio-Docs/sdk/glossary/#-authoring---spritestudio-side) of the current animation — from `start_label`'s frame plus `start_offset` to `end_label`'s frame plus `end_offset`, the rule an Instance part's start and end labels follow. `"_start"` and `"_end"` are the animation's first and last frame, unless it has a label of that name. A label the animation lacks returns `False` too, and the section and the playhead stay as they were. `ss_label_table()` lists the current animation's labels in frame order (`ss_label_table("walk")` another animation's): each of its `.labels` has a `.name` and a `.frame`, and `.start_frame` / `.end_frame` are the animation's own range.
- **Playback finished**: `ss_is_finished()` reports whether every configured loop has played. A **state**, not a pulse — it latches on completion and stays true until the next `ss_play()` or a switch to another animation, so a screen can ask about a completion it did not witness. It is not `not ss_is_playing()`: `ss_stop()` also stops playing but is not a completion, and this is what tells the two apart. Never true under an infinite loop count. The rising edge is the `on_animation_finished` callback; with a sequence, both describe the sequence being spent rather than each clip in it.
- **Playback Direction**: `ss_set_playback_direction(direction, style)` takes the two enumerators `ssruntime` exports — `DIRECTION_FORWARD` / `DIRECTION_BACKWARD` and `STYLE_NORMAL` / `STYLE_PINGPONG` — so reverse is `ss_set_playback_direction(ssruntime.DIRECTION_BACKWARD, ssruntime.STYLE_NORMAL)` and ping-pong is `STYLE_PINGPONG`. Prefer them to the bare `0` / `1`. Read the current setting back with `ss_get_playback_direction()` / `ss_get_playback_style()` — these report the *setting*, not the instantaneous heading, so a ping-pong return leg still reads forward. `ss_is_playing_forward()` is the actual heading. SpriteStudio has no reverse audio, so a sound key crossed on a backward leg is not meant to sound: the player's own sounds already follow this, and a sound you play yourself from an event should check it too.
- **Loop boundary**: `ss_just_looped()` reports whether the last update crossed one. A **pulse**, not a state — true only inside the tick that crossed, so reading it a tick late reads false.
- **Frame Skip**: on by default, so playback follows the clock — after a stall it catches up by skipping ahead, and a 2-second animation always takes 2 seconds. `ss_set_frame_skip_enabled(False)` never skips a frame, and falls behind the clock instead when the game cannot keep up. Use it when every frame must be seen (a short effect, a frame-counted cutscene). Also available as the constructor argument `frame_skip=False`.
- **Part Query**: `ss_part_transform("part_name")` retrieves the local transform (x/y/rotation/scale) of the part for the most recent frame. For the whole part-query set, and for making a displayable follow a part, see the **Part Tracking** section (§5) below.

### Mixing Animations (Crossfade and Layering) { #mixing-animations }

A player can blend from one animation of its `.ssab` into another instead of cutting, and layer one animation over another — a wave over a walk, a blink over anything. It keeps a stack of **tracks**: track 0 is the animation `ss_set_animation()` sets up, and each track above it layers its own animation over the pose below.

```renpy
# Fade from whatever is playing into "walk" over 0.3 seconds
$ ringo.ss_crossfade(0, "walk", 0.3)

# Play "attack1" once over the top...
$ ringo.ss_set_track_animation(1, "attack1")
$ ringo.ss_set_track_loop_count(1, 1)

# ...wait for it to finish, and fade it out
while not ringo.ss_is_track_finished(1):
    $ renpy.pause(0.05, hard=True)
$ ringo.ss_fade_track(1, 0.0, 0.2)
```

- **A crossfade on track 0 switches at the call.** From then on `ss_get_current_animation()` names the incoming animation, and `ss_is_finished()`, `on_animation_finished` / `on_animation_looped` and the events describe it — the outgoing animation running out during the fade does not finish the player. `ss_set_animation()` of the animation you faded away from switches back to it; `ss_set_animation()` of the one you faded to does nothing, and the fade carries on.
- **What carries over.** Speed, playback direction, frame skip and a frame-rate override belong to the track, so the incoming animation plays the way the outgoing one did, and it gets the loop count you set with `ss_set_loop_count()` (the constructor's `loop` otherwise). A pending sequence is dropped, as with `ss_set_animation()`; part overrides stay. `on_animation_started` is not called: the animation was switched, not started.
- **Layering.** `ss_set_track_animation(track, name)` lays an animation on a track without a fade. `ss_set_track_alpha(track, alpha)` sets how strongly the track applies, and `ss_fade_track(track, alpha, duration)` fades it there. `ss_set_track_blend(track, ssruntime.TRACK_BLEND_ADDITIVE)` adds the track onto the pose instead of mixing it in. A track moves only the attributes its animation has keys for.
- **Each track has its own playback settings** — `ss_set_track_speed()`, `ss_set_track_loop_count()`, `ss_set_track_playback_direction()`, `ss_set_track_frame_skip_enabled()`, `ss_set_track_frame_rate()` — and they reach every animation laid on the track later. Track 0's are the player's own (`ss_set_speed_scale()` and the rest). The loop count is the exception: an animation laid on a track loops forever until you set its count, so set it after laying the animation.
- **A finished track holds its last frame** and stays mixed in until you fade it or empty it with `ss_clear_track(track)`. `ss_is_track_finished(track)` reports it, as `ss_is_finished()` does for track 0, and `ss_track_just_looped(track)` is its loop pulse. Only track 0 finishing ends the player's playback.
- **Starting in step.** `ss_set_track_sync(track, ssruntime.TRACK_SYNC_START)` before laying an animation starts it at the same point of its cycle as track 0 — two walk cycles keep their stride.
- **Playback control acts on the whole stack.** `ss_pause()` / `ss_resume()` / `ss_stop()` hold, release and stop every track and fade; `ss_play()` restarts track 0 only. The other tracks carry on after track 0 has finished, but independently played Instance and Effect parts hold from then on.
- **`ss_set_animation()` resets the stack** to track 0 alone, so lay your layers again after it. The stack is not saved either: a loaded save brings the player back on track 0's animation at its saved frame, without the other tracks.
- **Several animations on one track.** `ss_add_track_source(track, name, weight)` adds another animation to a track and returns its handle; `ss_set_source_weight(source, weight)` sets the proportions, as in a walk-to-run blend. `ss_track_main_source(track)` is the handle of the animation the track was given. The runtime reuses a handle once it releases that source (the outgoing side of a finished crossfade, for one), so ask for it again rather than keeping it.

| Call | What it does |
|---|---|
| `ss_crossfade(track, name, duration)` | Fade the track over to another animation, in `duration` seconds (above 0) |
| `ss_set_track_animation(track, name)` | Lay an animation on the track, without a fade |
| `ss_clear_track(track)` / `ss_track_count()` | Empty a track / how many tracks there are |
| `ss_set_track_alpha(track, alpha)` | How strongly the track applies, `0.0`–`1.0` |
| `ss_fade_track(track, alpha, duration)` | Fade the track's alpha, in `duration` seconds (above 0) |
| `ss_track_fade_progress(track)` / `ss_cancel_track_fade(track)` | How far the fade in flight has got (`0.0`–`1.0`, `None` when not fading) / stop it there |
| `ss_set_track_blend(track, blend)` | `ssruntime.TRACK_BLEND_MIX` (default) or `TRACK_BLEND_ADDITIVE` |
| `ss_set_track_sync(track, sync)` | `ssruntime.TRACK_SYNC_FREE` (from the top, default) or `TRACK_SYNC_START` (in step with track 0) |
| `ss_set_track_frame(track, frame)` | Move the track's playhead |
| `ss_is_track_finished(track)` / `ss_track_just_looped(track)` | The track's animation has played its loops (state) / wrapped this update (pulse) |
| `ss_set_track_outgoing_event_threshold(track, threshold)` | Let the outgoing side of a crossfade fire events (see §8) |
| `ss_add_track_source(track, name, weight)` | Add another animation to a track; returns its handle |
| `ss_set_source_weight(source, weight)` / `ss_set_source_frame(source, frame)` / `ss_set_source_event_threshold(source, threshold)` | One source's weight, playhead, and the weight from which it fires events |

The settings read back through the matching `ss_get_*` (`ss_is_track_frame_skip_enabled()` for frame skip). A setter returns `False` when it is refused — an unknown animation, a track or handle that does not exist, a `duration` of 0 — and a getter returns `None` where there is nothing to read.

---

## 5. Part Tracking (Following a Specified Part)

A feature that makes a displayable you provide (a weapon, an effect, a hit marker) follow a specified part every frame. The child is **composited into the player's own render** at the part's position. You own the child and its contents; the player only draws it — and because it rides inside the player's render, any `at` clause, `Transform`, or `zoom` applied to the player carries the child along with it.

> The child can be any Ren'Py displayable: an image name, a `"file.png"`, a `Text(...)`, a `Solid(...)`, a `Transform(...)` — even another `SSPlayer`. It is offered the player's whole box, so give a `Solid` an `xysize`, and an `SSPlayer` a `size=`, which puts its origin at the centre the default `anchor` pins to the part.

Configure it by passing `attachments=` to the constructor, as a `{part_name: child}` dict. Each child gets the defaults in the table below; `ss_attach()` ([Registering from a Script](#registering-from-a-script)) sets the others.

```renpy
# sword.png is an image of your own; bone_14 is a bone in Ringo's right hand
image ringo = SSPlayer(
    "ss_assets/Ringo/Ringo.ssab",
    attachments={"head": Text("!", size=40), "bone_14": "sword.png"},
)
```

| Setting | Description |
|---|---|
| **part** | The name of the part to follow (the part's name in SpriteStudio). `ss_part_names()` lists them |
| **child** | The displayable to make follow |
| **anchor** | Which point of the child is pinned to the part, as a 0–1 fraction of its size. `(0.5, 0.5)` centers it (default); `(0.5, 1.0)` puts its bottom edge on the part — the grip of a held item. This is also the rotation / scale pivot |
| **angle** | A fixed rotation offset in degrees (clockwise-positive) added on top of the part's own rotation, so the child's rest orientation lines up with the part's local axis |
| **drive_position** | Reflect the part's position. On by default |
| **drive_rotation** | Reflect the part's rotation. On by default |
| **drive_scale** | Reflect the part's scale as well. **Off by default** — a follower is placed *at* the part, not sized by it |
| **on_hide** | Behavior on frames where the part is hidden. `"follow"` (keep drawing; default) / `"hide"` (drop the child for those frames) |

### Registering from a Script

Attachments can also be added and removed at runtime instead of through the constructor.

```renpy
# sword.png and aura.png are images of your own.
# Grip the sword by its bottom edge at the right hand's bone, turned to point out of the hand
$ sword = ringo.ss_attach("bone_14", "sword.png", anchor=(0.5, 1.0), angle=90)

# Also reflect the part's scale, and stop drawing on hidden frames
$ ringo.ss_attach("head", "aura.png", drive_scale=True, on_hide="hide")

# Remove (by child, by part, or all of them)
$ ringo.ss_detach(child=sword)
$ ringo.ss_detach(part="bone_14")
$ ringo.ss_clear_attachments()
```

| Method | Description |
|---|---|
| `ss_attach(part, child, drive_scale, on_hide, anchor, angle, drive_position, drive_rotation)` | Adds an attachment and returns the normalized child (pass it back to `ss_detach`) |
| `ss_detach(child=None, part=None)` | Removes every attachment matching that child and / or part, and returns the number removed. With neither given it removes nothing |
| `ss_clear_attachments()` | Removes every attachment and returns the number removed |
| `ss_attachments()` | The current attachments as `(part_name, child)` pairs |
| `ss_part_names()` / `ss_find_part_index(name)` | Every part's name, in part-index order / one part's index (`-1` if the part is not in the asset) |
| `ss_is_part_hidden(name)` | Whether the part is hidden on the last rendered frame |
| `ss_is_part_skinned_mesh(name)` | Whether the part is a bone-skinned mesh — a poor follow target (see the note below). Static, so it answers before the first frame |
| `ss_part_transform(name)` | The part's transform for the last rendered frame, or `None` |
| `ss_part_quad(part)` / `ss_hit_test_part(x, y, parts)` | The outline the part is drawn with, and which part is at a point (see **Outlines and Hit Testing** below) |

> When you only need the part's position at a single moment (a projectile spawn point, for example) rather than continuous following, calling `ss_part_transform()` directly is simpler.

> **`show <tag>` draws a copy.** An `SSPlayer` registered with `image` is duplicated every time it is shown, so `attachments=` given to the constructor does carry into the copy — but a later `ss_attach()` on the variable you kept edits the template, not what is on screen. To attach while the game runs, keep one instance and show that object with `show expression ringo as ringo`, as in §4.

### Timing and Accuracy

A child is placed from the same pose as the frame it is drawn with, so **it never lags the animation**.

`ss_part_transform()` returns the pose the children are placed from, in pixels from the animation's origin. That origin sits at the canvas's pivot (see [Size and Placement](#size-and-placement)), or at the centre of the box when you pass `size`.

| Key | Meaning |
|---|---|
| `x` / `y` | Position in px, relative to the animation origin. Y is **down-positive** |
| `rotation` | Degrees, **clockwise-positive** |
| `xscale` / `yscale` | Scale as a **magnitude** (always positive) |

It returns `None` until the first frame has been rendered, and for a name the pack has no part of. A child whose part reads `None` is simply skipped for that frame. A hidden part still returns its transform: hide the child with it through `on_hide="hide"`, or check `ss_is_part_hidden()`.

`anchor` doubles as the rotation / scale pivot, and the child's unrotated size is measured every frame, so a child that changes size keeps its anchor. A hand part carries the wrist angle, so a held item usually needs an `angle` offset to lie along the fingers rather than standing straight up.

### Outlines and Hit Testing { #outlines-and-hit-testing }

`ss_part_quad(part)` returns the outline a part (a name or index) is drawn with on the last rendered frame: four `(x, y)` corners — the top left, top right, bottom left and bottom right of the part's own art — in the same space as `ss_part_transform()`. The corners go wherever the pose takes them, so a rotated or skewed part's four points are not an upright rectangle.

- **A part with a cell**: the four corners it is drawn with, skew and vertex deform included.
- **A mesh part**: the upright box around its vertices.
- **A shape part**: its size around its pivot. A vertex deform that pulls a corner outside the size is not followed.
- **`None`**: a NULL, bone, Instance or Effect part (none of them draws anything of its own), a hidden part, a part the pack lacks, and before the first frame. A part drawn fully transparent still has an outline.

`ss_hit_test_part(x, y, parts=None)` returns the index of the front-most part whose outline holds the point `(x, y)`, in the same space, or `-1`. `parts` limits it to some parts, by name or index; a name the pack lacks is skipped.

```renpy
# Which part of Ringo is at this point?
$ hit = ringo.ss_hit_test_part(20, -150)
$ part = ringo.ss_part_names()[hit] if hit >= 0 else None

# Only the head and the body count
$ hit = ringo.ss_hit_test_part(20, -150, ["head", "body"])
```

### Mirrored Parts

A part's pose can be a **reflection**, not merely a rotation and a scale. That happens whenever the part or one of its ancestors carries a negative scale in SpriteStudio, and it is common in real artwork — building the right-hand parts by mirroring the left-hand ones is ordinary practice.

**The position is always exact, and so is the direction the part faces** — `rotation` is the angle of the part's own +X axis whether or not the part is mirrored. What a child cannot receive is the reflection itself: `xscale` / `yscale` are magnitudes, so the sign that carries the mirror is dropped and **a child is never mirrored**, with or without `drive_scale`.

One consequence is worth knowing, because it does not look like a scale problem. A reflection is described as a rotation plus a flip of the Y axis, so a part that is *purely* mirrored left-to-right, with no rotation of its own, reports `rotation` as `±180` rather than `0`, with `xscale` and `yscale` both still positive. Take the Y flip away and a half-turn is what remains: the child is drawn **upside-down rather than mirrored**. That triple is **exactly what a part genuinely rotated by half a turn reports**, so these three values cannot tell the two apart.

Design around it like this:

- A **symmetric** child is unaffected. It looks the same mirrored, and its position and angle are exact.
- For an **asymmetric** child on a mirrored part, supply the mirrored artwork yourself, or pin it to a part that is not mirrored.
- The player does not report whether a pose is a reflection, so when it matters, check the part **and its parents** in the source project. Note that two mirrors cancel: a mirrored part under a mirrored parent is not mirrored.

> **Mirroring the whole sprite mirrors its children with it.** `at Transform(xzoom=-1.0)` applies to the player's finished output, and attachments are composited inside that output, so a child flips along with the artwork. For a character turning around, that is usually what you want; when it is not — a name plate or a gauge that has to stay readable — mirror the player and place that element outside it rather than attaching it.

### Notes

- **Children draw in front of the whole sprite.** They cannot be inserted between parts, so a child cannot be made to pass behind the character's body.
- The part name does not have to exist yet. A child registered for a part that is not in the current animation is simply not drawn, and starts riding on its own once the part appears.
- Part names resolve against the parts of the pack the player itself is playing. **Parts inside an Instance part (the child animation) cannot be specified** (the Instance part itself can).
- If several parts share a name, the **first** one in the pack is used. Rename duplicates in SpriteStudio when you need a specific one.
- **A bone-skinned mesh part cannot be followed directly.** A mesh part bound to bones (a deforming part such as a hand or a face) has its vertices drawn by bone skinning, while the part's own transform stays at its setup node position — usually near the character root. So attaching a child to such a part makes the child snap near the root rather than onto the visible art. To follow that spot, add a **NULL** or **BonePoint** part at it in SpriteStudio and target that part's name instead; a bone or joint part works the same way. Ringo's hands, legs, ears and tail are skinned meshes, which is why the samples above use `bone_14`, a bone in its right hand. `ss_is_part_skinned_mesh("part_name")` reports whether a part is one of these — and `ss_attach` logs a one-time note (in `log.txt`) when it is handed such a target. A deform-only (rigid) mesh, which has no bones, follows fine and is not flagged.
- **A part's skew is not carried to its follower.** SpriteStudio applies skew (shear) as a per-part deform that is *not* passed down to a part's children, and a follower behaves like a child — so a follower pinned to a sheared part rides its position, rotation and scale without the shear, and one under a sheared *parent* is unaffected by that parent's shear. This matches the editor. The art itself still draws sheared; only the pose a follower receives leaves skew out.
- Several children can ride the same part, and one player can carry as many attachments as you like.
- Attachments are plain data, so they are **saved with the game and survive rollback** — there is no re-registration step after a load.
- A child that fails to render is skipped for that frame and can never break the sprite.

---

## 6. Part Overrides (Part Color / Cell / Visibility)

Per-part runtime overrides let a script say "make this part this color / this cell / hidden **now**". An override wins over both the keyframe and any animation blending, so it does not have to fight the animation.

```renpy
# Tint a part red (1 = Mul). Applies to normal (image) parts.
$ ringo.ss_set_part_color_override("apple", "#f00", blend_op=1)

# Make a part draw a different cell (cellmap name is written without ".ssce").
$ ringo.ss_set_part_cell_override("apple", "Ringo", "effect3")

# Force-hide a part, cascading to its descendants.
$ ringo.ss_set_part_visibility_override("apple_base", True, cascade=True)

# Revert
$ ringo.ss_clear_part_color_override("apple")
$ ringo.ss_clear_all_part_overrides()
```

| Method | Description |
|---|---|
| `ss_find_part_index(name)` | Part index, or `-1` if the part is not in the asset |
| `ss_set_part_color_override(part, color, blend_op=0, priority=1)` | Part Color override (single color) |
| `ss_set_part_color_override_corners(part, corners, blend_op=0, priority=1)` | Four-corner form: left-top, right-top, left-bottom, right-bottom |
| `ss_set_part_cell_override(part, cellmap_name, cell_name, priority=1)` | Draw a different cell |
| `ss_set_part_visibility_override(part, hide=True, cascade=False)` | Force-hide (`hide=False` reverts to the animation) |
| `ss_clear_part_color_override` / `ss_clear_part_cell_override` / `ss_clear_part_visibility_override` | Clear one override on one part |
| `ss_clear_all_part_overrides()` | Clear every override on the player |
| `ss_cellmap_names()` / `ss_cell_names(cellmap_name)` | Discover the cellmap / cell names you can pass to a cell override |

The `part` argument of every method takes either a **part name** or a **part index**, and the call returns `False` when the part is unknown or the runtime rejects it.

**Colors** take any Ren'Py color form — `"#f00"`, `(255, 0, 0)`, `Color(...)`, or a packed `0xRRGGBBAA` int.

The cellmap / cell names you can pass to a cell override are enumerated from the pack:

```renpy
$ print(ringo.ss_cellmap_names())       # -> ["Ringo", ...]
$ print(ringo.ss_cell_names("Ringo"))   # -> ["eye2", "eye3", ...]
```

> **On using part indices**: Part indices are stable within one asset (the same `.ssab`), so if you set overrides frequently, resolve the name once with `ss_find_part_index()` and reuse that index.

### Blend operation (`blend_op`)

The `blend_op` of `ss_set_part_color_override()` offers the same four operations as the keyframed Part Color.

| Value | Blend operation |
|---|---|
| `0` | Mix (default) |
| `1` | Mul (multiply) |
| `2` | Add |
| `3` | Sub (subtract) |

An out-of-range value fails the call and returns `False`.

### Priority mode (`priority`)

Part Color and cell overrides conflict with the animation, so they take a `priority` (visibility does not — it is a plain force-hide flag, and any new animation clears it):

| Value | Priority mode | Behavior |
|---|---|---|
| `0` | OverwriteOnNextKeyframe | The override applies until the animation data updates that attribute |
| `1` | HoldUntilNextAnimation (default) | The override wins for the current animation and is cleared when a new animation is set up |
| `2` | Permanent | The override applies for as long as the same animation data (`.ssab`) is playing, surviving animation changes |

### Notes

- **Color** applies to normal parts, **cell** to normal and mask parts; other part types silently ignore the override (the call still returns `True`). In Ringo, `body`, `apple`, the eyes, the nose and the brows are normal parts; `head`, the ears, hands, legs and tail are mesh parts.
- Colors are interpreted in the same 8-bit sRGB space as the authored Part Color, and alpha is pre-multiplied by the runtime — pass the color as authored, without converting it yourself.
- A cell override is resolved when you set it, so an unknown cellmap / cell name fails immediately (returns `False`).
- An override lasts across animation changes as its priority mode says, so pick the mode that expresses what you want.
- Overrides are restored when a saved game is loaded, so a costume change survives save / load. One-shot (`priority=0`) overrides are the exception — they are momentary by design and are not carried across a save.
- Overrides do not reach parts **inside** an instance part (the child animation runs as a separate player). Force-hiding the instance part itself does stop its contents from being drawn.

> **On when an override is reflected in the drawing**: setting or clearing an override redraws the sprite immediately, even while playback is stopped or paused — you do not have to nudge the frame to make it appear.

> [!NOTE]
> **Whole texture vs. one part.** The *cell* override here repoints a single part to a different cell of the same texture. To swap the **entire** texture at runtime — a costume or palette change that applies to every part sampling it — use `ss_set_cellmap_texture()` instead; see section 7, *Runtime Texture Replacement*, below.

---

## 7. Runtime Texture Replacement (Costume / Expression Changes)

Swap the texture an animation samples from — **at runtime, from your script** — without touching the original data. This is how you do a costume change or a dynamic facial expression: prepare a second atlas with the **same layout** and bind it in place of the pack's own.

This is different from the Part Overrides above. A *cell* override repoints **one part** to a different cell of the same texture; a texture replacement swaps **the whole texture** wherever it is drawn.

```renpy
# Bind a re-coloured copy of Ringo.png (an image of your own) in place of the "Ringo" cellmap.
$ ringo.ss_set_cellmap_texture("Ringo", "ss_assets/Ringo/Ringo_night.png")

# Restore the pack's own atlas.
$ ringo.ss_set_cellmap_texture("Ringo", None)
```

| Method | Description |
|---|---|
| `ss_texture_names()` | The texture names you can replace (every cellmap, plus any texture-change target) |
| `ss_set_cellmap_texture(name, texture)` | Replace the atlas `name` binds; `texture` is any displayable (an image name, `"file.png"`, or a Displayable). `None` restores the original |
| `ss_get_cellmap_texture(name)` | The displayable currently overriding `name`, or `None` when it is not overridden |

The `name` is a **cellmap name** (written without `.ssce`, e.g. `"Ringo"`), or the **file name** of an image the animation switches to with a texture change (e.g. `"common.png"`) — not the file name of a cellmap's own image. `ss_texture_names()` lists the valid ones, and an unknown name returns `False`. A pack made only of Instance parts, such as `Ringo_tyu`, has none.

### Notes

- **Same size and layout.** The replacement is assumed to be an atlas of the same size and cell layout as the original — the cell rectangles and UVs are unchanged, so a texture of a different resolution samples a different region. Swap in a re-skin, not an arbitrary picture.
- **Whole-texture, not per-part.** The swap takes effect everywhere that texture is drawn in this player, including instance sub-animations that bind the same file. To repoint a single part, use a cell override instead.
- **Texture changes are covered.** When the animation itself switches textures on the timeline (an authored *texture change*), replacing the cellmap also covers those frames — the cellmap and its texture-change target resolve to the same image here.
- **Survives save / load.** A replacement set from your script is restored when a saved game is loaded, so a costume change persists.
- Setting or clearing a replacement redraws the sprite immediately, even while playback is stopped or paused.

---

## 8. Handling Animation Events (User Data / Signals)
You can receive the [User Data and Signals](https://cri-middleware.github.io/SpriteStudio-Docs/sdk/glossary/#-authoring---spritestudio-side) keyed on the timeline in SpriteStudio within Ren'Py. This makes it possible to play sound effects on specific frames, or to set a variable your script reads.

### Receiving via Callbacks (Event-Driven)
By passing corresponding functions during the `SSPlayer` instance creation, you can trigger logic at specific timings.

```python
init python:
    def my_signal_handler(player, frame, signal):
        print(f"Signal Received: Command={signal.command_id}, Params={signal.params}")

    def my_finish_handler(player):
        print("Animation reached the end")
```
```renpy
# Register callbacks and play once. Boss.ssab stands for a pack of your own
# with Signal keys: Ringo has none.
image boss = SSPlayer(
    "ss_assets/Boss/Boss.ssab",
    loop=1,
    on_signal=my_signal_handler,
    on_animation_finished=my_finish_handler
)
```

**Available Callback Arguments:**
- `on_user_data`: Called when User Data is reached. The event carries the values the key sets in `integer`, `string`, `point` as `(x, y)` and `rect` as `(left, top, right, bottom)`; a value the key does not set is `None`
- `on_signal`: Called when a Signal is reached
- `on_audio`: Called when an audio playback specified frame is reached. The player plays the sound itself, so use this to react to it (a subtitle, say), not to play it again
- `on_animation_finished`: Called once every configured `loop` has played. Never fires under an infinite loop, nor on a commanded stop
- `on_animation_looped`: Called each time a loop iteration completes; the final iteration fires `on_animation_finished` instead
- `on_animation_started`: Called when `ss_play()` starts playback, when the player is shown again and restarts, and when a sequence moves on to its next animation. Not called for the animation a player starts on when it is first shown

> [!NOTE]
> Callbacks are invoked from the drawing thread in the form `cb(player, frame_index, event)` for the per-part events, and `cb(player)` for start/finish/loop. `frame_index` is the frame the key is **authored** on, which is not necessarily the frame it was noticed on — one update can step across several and fires every key in between. The event itself carries `part_index` and `part_name` (`None` when the pack has no name for that part). To support pickling during rollback, please pass module-level functions rather than lambdas or local functions. A callback runs as its frame is drawn, and Ren'Py keeps drawing the scene under the game menu, so one can run while the player is on the save screen — just as SpriteStudio sounds keep playing there. Keep a callback to what may happen at any moment, such as setting a variable or `renpy.notify()`, rather than jumping to or calling a label.

> [!NOTE]
> **Events under [animation mixing](#mixing-animations).** Each event comes from one animation, and carries `source`: the handle of the animation that fired it (`ss_track_main_source()` / `ss_add_track_source()` hand out the same handles). By default only track 0's animation fires. In a crossfade on track 0 that is the incoming side, from the first frame of the fade, while the outgoing side falls silent as the fade begins — so the events the outgoing animation reaches during the fade are not reported, which a game that counts them will notice. `ss_set_track_outgoing_event_threshold(0, 0.5)` lets the outgoing side fire through the first half of each fade on track 0 (the setting stays), and `ss_set_source_event_threshold(handle, 0.0)` lets a layered animation fire.

> [!NOTE]
> **The frame playback starts on fires once playback moves.** Its keys fire with the first frame drawn while the player plays. `ss_pause()` right after `ss_play()` shows that frame with no event and no sound, and `ss_resume()` fires them, once; `ss_stop()` right after it drops them, and the next `ss_play()` fires its own. The same goes for `still`, and for an animation laid on track 0 by `ss_crossfade()` or `ss_set_track_animation()` while the player is paused. A save keeps them waiting, so `ss_resume()` after a load or a rollback still fires them. Moving the playhead in the meantime with `ss_set_frame_no()` or a section reports the frame it lands on instead, paused or not.

To read the events from your script instead, call `ss_poll_events()`: it returns what happened since the last call, one entry per frame, each with `.frame_index`, `.users`, `.signals` and `.audios`. The demo's [`scene_viewer.rpy`](https://github.com/cri-middleware/SSPlayerForRenPy/blob/HEAD/game/scene_viewer.rpy) reads it in `ss_drain_events()`.

---

## 9. Utilities

### One-Shot Playback Made Easy (`ss_play_once`)
Plays any `.ssab` once (effect or full-screen cutscene). With `wait=True`, it waits until playback finishes and automatically disappears (a click ends the wait early, as it ends a `pause`); hide a non-waiting one by passing the tag `ss_play_once` returns (the `tag=` you gave, if any) to `ss_hide_once(tag)`.
```renpy
$ ss_play_once("ss_assets/ParticleEffect/e038.ssab", "hit",
               at=Transform(xcenter=640, ycenter=360), wait=True)
```
`ss_duration("ss_assets/Ringo/Ringo.ssab", "attack1")` returns the duration in seconds for one cycle of that animation, so a character's "play and wait" can be written as `show ringo attack1` + `$ renpy.pause(ss_duration(...))`.

### Checking Behavior (Diagnostics)
In developer mode, `[SSPlayer] native runtime loaded | N pack(s): …` is output to the log on startup. By calling `ss_diagnostics()` in the console (Shift+O), you can check the runtime status and a list of detected packs. If an `.ssab` cannot be read, you will get a clear error containing its path (relative to `game/`).

---

## 10. SpriteStudio Browser (Shift+B): Discover, Preview, and Copy Snippets

Press **Shift+B** in developer mode to open the **SpriteStudio Browser** — a built-in inspector that turns "which pack do I play, and how?" into a two-click answer. It is developer-mode only (the hotkey is disabled in release builds) and overlays the running game, so you can call it up at any point of the story — not in the main menu or the game menu, where Ren'Py hides overlays.

> [!TIP]
>
> <video autoplay loop muted playsinline width="100%">
>   <source src="assets/2-asset_browser.webm" type="video/webm">
> </video>
> <img src="assets/2-asset_browser.webp" alt="The SpriteStudio Browser over the running demo: choosing the Ringo pack plays it in the preview, clicking animation names switches between them, and Save snippet writes the generated snippet to ss_snippets.txt in the project folder, shown open in a text editor." width="100%" style="display: none;" loading="lazy">

The window has three panes:

1. **Pack list (left).** Every `.ssab` under `ss_assets/` and the Auto Importer's `ss_output_dir` — including packs bundled inside an `.rpa` archive. Click one to select it.
2. **Live preview (center).** The selected animation plays for real (not a static thumbnail), alongside a metadata line — number of `animations`, `fps`, whether it has `effects`, and any external instance packs. Click any animation in the list to preview it instantly. A pack opens with the whole canvas it was authored on fitted into the preview and centred, however big or small that canvas is; that fit is what the zoom readout calls 100%. **1:1** shows the canvas at its own pixels instead — 100% is then its own size — and **Fit** goes back; the choice holds as you pick other packs. **Drag** the sprite to move it and **scroll the wheel** (or press `+` / `-`) to scale it, up to 16 times; **Reset view** (or `0`) puts it back as it opened. Scaling never interrupts playback, and the zoom is kept while you click through the animations of one pack.
3. **Snippet (right).** Pick a **role** — Character / One-shot / UI — and a ready-to-paste `.rpy` snippet is generated for that pack. The default role is inferred from the pack's contents (an effect-only pack defaults to One-shot, for example), so you choose the role while watching the animation instead of guessing.

Pressing **Save snippet -> ss_snippets.txt** appends it to **`ss_snippets.txt`** in your project root and copies it to the clipboard, ready to paste straight into your script. Press **Esc** to close.

Anything it lists loads by the exact path shown — including packs the [Auto Importer](import.md) just generated, since the asset index is refreshed on import.

### Stays in sync with the Auto Importer

You do not have to relaunch to pick up a brand-new pack, as long as `SpriteStudio_Source/` held a project when the game last loaded. Drop a new project into `SpriteStudio_Source/` and the [Auto Importer](import.md) converts it and refreshes the index on the next reload — with [hot reload](import.md#hot-reload) on (one **Shift+R** per launch) that reload happens by itself. Reopen the browser (**Shift+B**) and the new pack is in the list, ready to preview on the spot.

> [!TIP]
>
> <video autoplay loop muted playsinline width="100%">
>   <source src="assets/3-asset_browser_autoimport.webm" type="video/webm">
> </video>
> <img src="assets/3-asset_browser_autoimport.webp" alt="The SPR folder dragged into SpriteStudio_Source/ is converted while the game reloads by itself, and its packs appear in the SpriteStudio Browser, where one is chosen and plays." width="100%" style="display: none;" loading="lazy">
