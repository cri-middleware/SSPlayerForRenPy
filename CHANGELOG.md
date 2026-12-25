# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and the version is the `ss_renpy` package version
(`game/spritestudio/python/ss_renpy/__init__.py`, [PEP 440](https://peps.python.org/pep-0440/),
e.g. `7.0.0b1`).

## [Unreleased]

### Fixed
- **Instance parts stop after the loop count of their key.** Their
  sub-animation went on looping instead of holding its last frame.
- **An Instance part that starts partway shows its own effects and instances
  at once.** After a jump to a frame, the first draw looked them up at the
  start of its sub-animation, and a paused or stopped player kept that picture.
- **A reversed sprite starts from the last frame.** With
  `ss_set_playback_direction()` called before the sprite was first shown, or
  when a reversed sprite was hidden and shown again, playback began on the first
  frame: with `loop=1` it finished at once. With a section, it starts from the
  section's last frame, whichever of the two is called first.
- **An animation that starts partway shows again after it was hidden.** One whose
  start frame in SpriteStudio is not 0 drew nothing when its sprite was hidden
  and shown again.
- **A part override replaced by a one-shot does not come back.** After a color
  or cell override was replaced by one with
  `PRIORITY_OVERWRITE_ON_NEXT_KEYFRAME`, a load or a rollback brought the
  replaced one back.
- **A source file swapped for one with an older date is converted.** The auto
  importer looked at the newest date in the project folder only, so an image
  from an archive or a copy that keeps dates left the old art in place. The
  first launch after the update converts every project once.

## [7.0.0] - 2026-12-24

### Changed
- **The FlatBuffers Python runtime in `game/spritestudio/python/flatbuffers/`
  is 26.12.11, up from 25.12.19.** How a `.ssab` is read and drawn does not
  change.
- **Instance and Effect parts set to play independently hold while the player is
  paused, stopped or finished**, as in SpriteStudio's preview. They used to play
  on, and a player with one never stopped redrawing. The tick that ends the
  animation still reaches them; with mixed animations, it is track 0 that
  decides. `ss_resume()` carries them on, and `ss_play()` starts them over.
- **The events of the frame playback starts on wait until playback moves.**
  `ss_pause()` right after `ss_play()` fired that frame's user data, signals
  and sounds at once, though the player stood still; the first frame drawn
  after `ss_resume()` fires them now, once. `ss_stop()` right after
  `ss_play()` no longer fires them, and the next `ss_play()` fires its own.
  `show <tag> still` shows its first frame without them until `ss_resume()`,
  and an animation laid on track 0 while paused waits the same way. A save
  made while they wait keeps them for the `ss_resume()` after a load or a
  rollback. A game that relied on them arriving while paused receives them on
  resume. Seeks and sections report the frame they land on as before.
- **The converter refuses the per-part Inheritance Settings.** A pack whose
  root's inheritance rates differ from the defaults, or with a part that does
  not follow its parent's settings, fails to convert with an error naming the
  parts. It used to convert and draw differently from SpriteStudio, which
  deprecated these settings in version 6. SpriteStudio's "Convert Deprecated
  Features To Ver.6 Compatible." bakes them into keys.
- **The converter refuses a text part set as a mask.** It used to convert, then
  draw nothing for the part and mask nothing. Now it fails with an error naming
  the parts; use a shape, 9-slice or Mask part as the mask instead.

### Fixed
- **An effect carries on when only its independent playback changes.**
  Crossfading track 0 to an animation that keys the same effect part on the
  same frame, with independent playback set differently, used to start the
  effect over.

## [7.0.0b2] - 2026-12-02

### Fixed
- **`ss_part_names()` stays in part-index order when parts share a name.** It
  listed a shared name once, so every name after the repeat sat one place off
  its part index and `ss_part_names()[hit]` could name the wrong part. It now
  lists every part, and wherever a part is named, a shared name finds the first
  of its parts rather than the last.

## [7.0.0b1] - 2026-11-18

### Added
- Initial public release: `SSPlayer` displayable for SpriteStudio playback in
  Ren'Py, auto importer, asset browser, `SSCharacter` talking sprites, and
  desktop / Android / iOS / Web export support.
- Per-part **Override Layer**: colour, cell and visibility overrides that win
  over the keyframes (`ss_set_part_color_override` /
  `ss_set_part_cell_override` / `ss_set_part_visibility_override`, their
  `ss_clear_*` counterparts, and `ss_clear_all_part_overrides`), plus
  `ss_cellmap_names` / `ss_cell_names` to discover cell-override targets.
  Overrides are restored when a saved game is loaded (one-shot
  `OverwriteOnNextKeyframe` overrides excepted, being momentary by design).
