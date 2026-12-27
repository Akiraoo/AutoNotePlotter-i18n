# Release notes

English translation of [リリースノート.md](リリースノート.md) (the Japanese release notes). If they differ, the Japanese text is the
original.

## v2.1.1

You can now trim the silence off the end of a song, and Chinese has been added to the display languages. From v2.1.0 you can update
directly from the app's “Update” window (your work folder, settings and stem separation component are kept).

### What changed

- You can now cut the silence, the quiet sound or the part with no more notes off the end of a song. Click “✂ Trim song end”, to the left of
  the “Overview” at the bottom of the timeline, and choose where it gets quiet, a time after the last note, or a point set by hand. You can
  add a fade-out and hear it before you decide. Playback and the song exported to Beat Saber become shorter. The original audio file is not
  changed, and you can restore the original length at any time. See [chapter 4 of the tutorial](tutorial.en.md#trim-the-end-of-the-song).
- The trim is stored the same way as “Trim song end” in NLM (from v3.0.0-oz), so a trim made in one app also shows in the other.
- Added Chinese (Simplified and Traditional) to the display languages (translated by [Akiraoo](https://github.com/Akiraoo)). Choose it in
  “Setup” → “6. Language”. New texts that are not translated yet are shown in English, and some texts, such as the report after
  regenerating, are in Japanese.
- Adjusted the ranked maps used as pattern sources a little (about 3%).
- Updated the bundled Python and components to newer versions that include security fixes. Nothing changes in how you use the app.

### Good to know when updating

- Songs you made before may also change slightly the next time you regenerate them. The map from before regenerating stays in the history,
  so you can always go back.
- The ends of your existing songs are not cut automatically. Open the song you want to trim and use the button.
- NLM supports sharing the component that splits songs into four parts from v3.0.0-oz, so the two apps can now use one copy together (ANP
  from v2.1.0).
- If you are updating from v1.x, please also read “If you have been using an earlier version” under v2.0.0 below.

## v2.1.0

Notes now follow the vocals even where voices are layered, such as in choruses. ANP's side is now ready for sharing
the component that splits songs into four parts with NLM in the future, and there are also small fixes to importing songs.
**Because vocals are picked up differently, regenerating changes the map even for the same song.** From v2.0.0 you can update directly
from the app's “Update” window (your work folder, settings and stem separation component are kept).

### What changed

- Notes now follow the sung words even where voices are layered (harmonies, overdubs, choruses sung by several voices). Before, layered voices were
  not picked up as vocals, and the notes followed the drums instead.
- Evening out the rhythm (bars with the same music, back-to-back mirrored repeats) no longer removes clear vocal notes.
- Each hand's first note in a song now swings downward, and the hands no longer start crossed. In play records, starting with an upswing
  often led to missed cuts (expanded difficulties too).
- When you import a song whose tempo drifts partway through (such as a live recording not played to a click), the app now tells you.
  ANP builds the whole song with a single BPM, so in such a song the notes can drift away from the music partway through. The notice
  appears in the import window and the log when the tempo range across sections is larger than 1.5% (the same threshold as NLM's tempo
  estimation window). It only tells you; the import still goes on.
- Fixed garbled titles and artists in the import window for MP3 files tagged by older software (tags marked as Western text but actually
  holding Japanese Shift_JIS are read again, only when they are clearly Japanese; Western text with accents such as Pokémon or Björk is
  left as it is).
- ANP's side is now ready, ahead of NLM, for sharing the component that splits songs into four parts (PyTorch and Demucs, about 1 GB
  for the CPU version and about 5 GB for the GPU version) with NLM (Non-Linear Mapper) in the future, with only one copy on your PC.
  Once NLM releases a version that supports it, the other app uses the component where the first app installed it (the app you set up
  second does not need to install it). Either app can update or remove it, and before removing it or switching its type, the
  confirmation tells you that NLM uses it too. While one app is splitting a song, the other waits until it finishes (you can stop with
  “Cancel” in the import window). Nothing changes with the current NLM.
- Added “Remove component…” to the setup window (to free up space, or to install it again).

### Good to know when updating

- **Songs you made before also get different note positions and counts the next time you regenerate them.** In 12 songs we tried, notes
  increased by about 10% overall, and one song got about 40% more notes and became harder (some songs got fewer). If there are too many, lower
  the target density in “Density & difficulty”. The map from before regenerating stays in the history, so you can always go back. To keep a
  part as it is, add 「固定」 or #keep to the clip's name in NLM before regenerating.
- The tempo notice and the fix for garbled titles apply only when you import a song. Titles of songs you have already imported do not change,
  and the tempo notice does not appear for them.
- Sharing the component with NLM works only after NLM releases a version that supports it. Until then, ANP uses it on its own as before.
- If you are updating from v1.x, please also read “If you have been using an earlier version” under v2.0.0 below.

## v2.0.0

This version changes the default way maps are made and replaces some setting fields. The pattern of each bar is chosen from how ranked
maps place notes in places where the song flows similarly in melody, other instruments and drums (the reference pattern table),
doubles are placed where the drum sound chosen for each song plays, and where the music repeats right away, the second time is placed
as a mirror of the first. By default it avoids placements that are hard to swing (top-row downswings, side swings cut straight
sideways, doubles whose two directions differ by 45°, and so on), and it also revisits how positions connect between neighboring bars
and how patterns are used. The “Library” window is now “Density & difficulty”, where you set only the target density and the
“tech level” (−2 to +3); the “placement difficulty”, ★ band, year, difficulty and pattern frequency fields are gone. The screen can now
also be shown in English.
**Even for the same song, regenerating changes the map.** Because the way maps are made and the format of the settings change a lot,
the first number of the version is now 2. From v1.x you can update directly from the app's “Update” window (your work folder, settings
and stem separation component are kept; earlier settings are converted, and settings of fields that no longer exist are dropped).

### What changed

**New method (reference pattern table, doubles on drums)**
- The pattern of each bar is now chosen from how ranked reference maps place notes where the melody, other instruments and drums move
  in a similar way (the reference pattern table). Bars where no similar place is found are chosen by the lottery as before.
- Doubles are now placed where the drum sound chosen for each song (the snare for most songs) plays (the number of doubles in each
  section stays the same; only where they go changes. Songs where that sound plays on almost every hit keep the previous way).
- When the target density adds notes, doubles are now increased by the same ratio (before, the number of doubles stayed the same, so
  their share got thinner. Lowering the density, and songs whose target density is “Auto”, work as before).
- The reference pattern table is now included with the app (the download grows by about 23 MB and the installed size by about
  132 MB). Its status is shown in “Setup” → “4. Pattern library” and at the top of the “Density & difficulty” window, which tell you
  when it is missing or the wrong version (maps cannot be regenerated then).

**Repeat sets**
- Places where the music repeats right away (such as the second time through the same phrase) are detected from the movement of the
  vocals, accompaniment, bass and drums, and the second time is placed as a mirror of the first (hands swapped). Where it repeats three
  or more times, the repeats are grouped in pairs: “original, mirror, new placement, its mirror…”.
- Where only the end of the second time is arranged differently, it is mirrored up to the point where it still matches, and the end is
  placed normally.
- For sections with the same music (such as the first and second chorus), the second of every pair is mirrored.
- No repeat sets are made where a section instruction (such as Rest) is added (the instruction takes priority).
- Difficulties made with Create difficulties also mirror the second time of a repeat (notes are thinned out or added at the same places
  in the first and second time).

**Easier-to-swing placement (default)**
- Top-row downswings, and the same hand staying in the top row (repeated top rows), are now avoided. Notes with a top-row downswing
  dropped from about 2% of swings to about 0.4% (one fifth*). Signature moves no longer use patterns with top-row downswings either
  (except at tech level +3).
  <br><sub>* Counted on six of our own songs. It varies by song.</sub>
- Side swings cut straight sideways (← →) and doubles whose two directions differ by 45° or 135° (such as ↓ with ↘; skewed doubles)
  are no longer placed by default. Side swings in patterns are changed to the neighboring diagonal on the same side.
- Side swings and skewed doubles appear when you raise the tech level (a few skewed doubles from +2, and a few side swings at +3). You
  can also increase or decrease them in one place with the section instructions “Side swings” and “Double angles” (they take priority
  over the tech level).
- Up swings into the top corners (top right for the right hand, top left for the left hand) and placements where both hands open
  outward at the same time stay as before by default (the outward opening can be changed with “Hands apart” below).

**Continuity**
- Within the same part of the song, each hand's note positions are pulled gently toward those of the previous bar, so that they do not
  jump far between neighboring bars.
- When the pattern changes from bar to bar and the previous pattern was only partly used, it is continued in the next bars (up to two
  bars ahead) until it has been used to the end.
- Each song's habits in using the grid are stronger, so songs are less alike.

**Density & difficulty and choosing patterns**
- The “Library” button at the top is now “Density & difficulty”. Its window sets only the target density and the tech level (below).
  The basic settings of Import song use the same fields.
- Which difficulty of ranked maps patterns are taken from, and how rare they are, is decided by the tech level. At level 0 they come
  from Expert and Expert+ maps, with rarer patterns in the more intense parts. The − side uses more standard patterns (−2 takes them
  from Hard and Expert maps), and the + side also uses rarer patterns (from +2, only Expert+ maps). Maps are not narrowed down by year;
  patterns come from ranked maps of every year.
- Patterns are no longer narrowed down by ★ band; they are chosen from all ★ (the field for narrowing patterns by ★ band was removed).
  Songs where you had chosen a ★ band also use all ★ from the next regeneration. The same goes for derived difficulties made with
  Create difficulties.
- The year, difficulty, pattern frequency and wildcard ratio fields are gone, and so is the window that asked before regenerating with
  few patterns (for what happens to earlier settings, see “If you have been using an earlier version” below).

**Tech level**
- You can choose the “tech level” from six levels (−2 Very simple, −1 Simple, 0 Normal, +1 Slightly lively, +2 Lively, +3 Very
  lively). Set it for the whole song in the “Density & difficulty” window, for each derived difficulty in Create difficulties, and for
  one place with a section instruction (−2 to +2 from the song's level).
- It changes how much swings turn, how far the hands move, how the top row is used, how doubles differ in height, side swings and
  skewed doubles, and which maps patterns are taken from and how rare they are (above; a section instruction does not change these
  two). The − side avoids movement, top-row downswings and repeated top rows even more (−2 also evens out the height of doubles);
  the + side adds large movement, big turns and doubles at different heights. From +2 it also adds a few wrist-straining diagonals (↘ ↖
  for the right hand, ↙ ↗ for the left hand) and skewed doubles, and uses harder patterns for signature moves, with more of them. +3
  adds even more big turns and wrist-straining diagonals and a few side swings (1–3% of swings), and skewed doubles about as often as
  in human Expert maps (top-row downswings stay very few).
- What each level removes and adds is shown in the tech level table of the “Density & difficulty” window (the column under each level
  button; the same table is in the basic settings of Import song and in the Create difficulties window).
- The ★ (an estimate of BeatLeader's ★) hardly changes (★ depends mostly on the number of notes). To make a map harder, use the tech
  level together with the target density, the density line and Create difficulties.
- Resets (the form NLM warns about) are avoided at every level.
- By default, Create difficulties lowers the tech level by one step for each difficulty below the base (difficulties equal to or
  harder than the base use the same level as the base).

**Intent**
- Added the section instruction “Hands apart” (less / more), which reduces or increases places where both hands open outward at the
  same time.
- Added the section instruction “Tech level” (above).
- “Source sounds” can now combine several sounds (vocals + drums + bass, and so on; the “Vocals + Drums” button is still there).
- “Source sounds” and “Density” now compare the strength of the sounds within the section (sounds playing in quiet places are picked
  up too).
- Sections whose hit timings were re-picked with “Source sounds” or “Density” now get doubles decided the same way as sections without
  instructions (before, they were single-handed only; sections with “Doubles”, “Hit on snare” or “Kick accents” follow that
  instruction).
- When the section instruction “Density +1/+2” could not add notes, the reason (e.g. not enough vocal notes) and how to add more (e.g.
  add drums, bass or other instruments to the source sounds) are shown in the Instructions list, on the tracks and in the instruction
  panel. The overall density line now also applies to sections with a density instruction.
- In sections with “Speed limit −1”, doubles with another hit right next to them (within 0.2 s) are now made single-handed (the hit
  timing stays the same and there are slightly fewer notes; sections with “Doubles”, “Hit on snare” or “Kick accents” keep doubles).
  Places that still break the limit are listed in the regeneration report.
- The section instruction “Arm height” now has a “Lower” button only (the raising side had little effect and was removed).
- On the “Intent” track, drag the ends of an added instruction to change its length, or drag its middle to move it (it snaps to the
  start of a beat; with Alt, to the start of a bar).
- Ordinary instructions can no longer overlap. On the “Intent” track, the upper row holds ordinary instructions and the lower row
  holds same swings. Instructions that overlapped before are marked.

**Create difficulties**
- Each derived row now has only the density (ratio to the base) and the tech level (the ★ band, pattern range, pattern frequency and
  placement difficulty fields were removed).
- “All” under “Regenerate” is now a checkbox (clicking it while everything is checked unchecks everything, which makes it easier to
  regenerate only some difficulties).
- Hover over the numbers in the “Parity breaks” and “NLM warnings” columns of the result table to see what and where they are; click
  them for a list of places (“View” jumps to that place in that difficulty).
- Added ★ breakdown columns (Pass, Tech, Acc) to the list of current difficulties and to the result table.

**Notices when the generation method changes**
- Songs whose generation method has changed since they were last made are regenerated entirely with the current method, even if you
  choose “changed parts only” (so that they are not mixed with the previous map). Songs still made with the old method show “the
  generation method has been updated” in the pending-changes notice (top right of the 3D view) and in the window that asks how to
  regenerate.
- After you regenerate the base difficulty, you are now told when derived difficulties are still made with the old method (the
  pending-changes notice, an “Old method” tag in the Create difficulties window and a note in the Export to Beat Saber window).
  Regenerating them with Create difficulties brings them in line.
- You are also told when part of the song is still made with the old method after a “#fromhere” marker or “Regenerate this section”.
- Instructions from earlier versions that this version removed are not deleted but shown with a “Removed instructions (no effect now)”
  tag (see “If you have been using an earlier version” below).

**Languages**
- The screen can now be shown in English. The language when you first open the app follows the Windows display language (Japanese on
  a Japanese Windows, English otherwise). You can switch it in “Setup” → “6. Language”.
- Installing a language pack made by a translator (a single JSON file) makes other languages available as well. From the same section
  you can export a template to give to translators. See [Making a language pack](language-packs.en.md). To get a translation bundled
  with the official app, see [CONTRIBUTING.md](../CONTRIBUTING.md#english); the people who helped translate are listed in
  [TRANSLATORS.md](../TRANSLATORS.md).
- For people who cannot type Japanese, the Japanese words you write in NLM clip and marker names now have ASCII aliases (「固定」 in a
  clip name = `#keep`, 「ここから」 in a marker = `#fromhere`, 「ドラム」 = `#drums`, 「歌」 = `#vocals`, 「※」 at the start of a
  comment = `//`). When the screen is not in Japanese, the names the app writes are in ASCII too (generated clip names start with
  `Auto`, keeping a section adds `#keep`, and section names written when importing are in English).
- The words 「ドラム」 (drums) and 「歌」 (vocals) in marker names are now read as marks only when the name is just that word, or when it
  is a separate word set off by spaces or symbols (e.g. 「サビ ドラム」, 「サビ（ドラム）」). When it is part of another word, as in
  「ドラムソロ」 (drum solo), it is not read as a mark and stays part of the section name.
- The regeneration report and the progress log shown while regenerating are still in Japanese (on an English screen, one line where the
  report is shown notes that it is written in Japanese). The change list in the update window is shown in English too.
- Added naming rules for distributing modified versions ([ADDITIONAL_TERMS.md](../ADDITIONAL_TERMS.md), additional terms under
  section 7 of the GPLv3).

**Bug fixes**
- Fixed hit timings chosen by a section instruction (Source sounds, Density) being removed by the automatic adjustment that matches
  swing directions (the instruction's hit timings are kept and the automatic hit timing before them is removed instead).
- Fixed vocals, drums and other stems sometimes drifting or cutting out (no longer matching the notes) after clicking the ruler or a
  track to move the position during playback (hit sounds playing early is also fixed).
- Fixed comment-only section instructions stopping the repeat of same-music sections and consecutive mirroring, which changed the map.
  Also fixed a note sometimes being added at the end of a rest section.
- Fixed hands in the later part of a song sometimes swapping, starting from a repeat of a same-music section, when using “changed
  parts only” right after “Regenerate all”.
- Fixed consecutive mirroring and short back-and-forth patterns outside the section disappearing from the whole song (changing about
  40% of the map) when using “changed parts only” after “Regenerate this section”.
- Fixed the shapes of thin lines such as drums and bass appearing to change slightly while scrolling the tracks.
- Fixed the ★ field disappearing while the ★ was being measured (it now shows “★ measuring…”).
- Fixed the Export to Beat Saber window staying at “Loading…” and not opening when one of the connected drives does not respond (drives
  that do not respond are left out of the choices, and you are told when such a drive is selected).

**Other**
- The ★ in the top right of the 3D view now has a small breakdown (Pass, Tech, Acc) next to it (hover over the ★ to see what kind of
  difficulty each one is).
- Added guidance to the tutorial (chapter 9) and the README on what to declare when uploading to BeatSaver (the mark in exported maps
  and what to choose on the upload page).
- Repeat detection in songs (bars with the same music) is now rebuilt from the current way of picking up vocals (some previously
  imported songs still used the old way). The song analysis also no longer depends on the number of CPU cores. Every song recalculates
  its analysis once on the next regeneration.
- The replay screen no longer loads developer tools from an external site when you press Ctrl+Alt+I, etc.
- Replay panel (bottom left): the notice “The BL replay app has not loaded after 25 seconds”, shown while the app window is hidden
  (minimized or behind other windows), stayed on screen even after the window came back and the replay loaded. Fixed.
- Fixed problems when the app reads and writes its settings at the same moment. Very rarely, the settings looked empty for an instant,
  so the replay panel (bottom left) failed with “Replay not found”, remembered screen settings (such as the 3D view) were lost, or
  settings could not be saved (two saves at exactly the same moment could also corrupt the settings file).
- Starting the app again while it is already running no longer opens a second one; the window of the running app comes to the front
  instead (before, it asked “Open another one?”, and with two open, both wrote the same settings and work folder at the same time, so
  changes made in one of them could be lost).
- Updated internal components (numba 0.68.1, pip 26.3 used to install the stem separation component, etc.). Generated maps do not
  change.
- Updated filelock in the stem separation component to 4.3.3 (fixes known vulnerabilities found in 4.2.7, in parts not used when
  separating stems). If you installed the component with an earlier version, “Setup” at the top gets a mark and tells you about a
  recommended update (it still works as is; about 2 MB to download).

### If you have been using an earlier version

- **Songs you made before are regenerated in full on the next regeneration, with the message “the generation method has been
  updated”** (reference pattern table, doubles on drums, repeat sets). The same happens if you choose “changed parts only”. Clips you
  edited in NLM and clips with #keep (or 「固定」) in their name are kept. For parts you want to keep as they are, add #keep to the clip
  name in NLM before regenerating. The map from before the regeneration stays in History, so you can always go back.
- The first “changed parts only” regeneration right after regenerating all may move some notes a little even where you did not
  change instructions (from the second time on, they do not move).
- In songs with a “#fromhere” marker, only the part after the marker gets the current method; the part before it keeps the old method.
  To bring the whole song to the current method, remove the “#fromhere” marker and regenerate all.
- Derived difficulties stay with the old method when you only regenerate the base (exporting as is gives a map that mixes methods).
  Regenerate them with Create difficulties to bring them in line.
- The settings of the Library window (now “Density & difficulty”) become as follows.
  - The target density is kept as it is.
  - Songs whose “placement difficulty” was “up to easy” get tech level −1; “up to normal” and “up to hard” get 0.
  - Year, difficulty, pattern frequency and ★ band are dropped (which maps patterns come from and how rare they are is decided by the
    tech level, and all years are used).
  - The wildcard ratio field is gone, and the ratio is now 10% for everyone (a ratio changed in the earlier window is no longer used).
- “Up to easy” in a Create difficulties row sets that row's tech level one step below the default. The row's ★ band, pattern range and
  pattern frequency are removed and return to the default.
- 「1段やさしく」 (one band easier) and 「1段難しく」 (one band harder) of the ★ band section instruction are converted to “−1 simpler”
  and “+1 livelier” of the tech level.
- The following instructions no longer have any effect. They are not deleted but shown with a “Removed instructions (no effect now)”
  tag in the Instructions list and on the “Intent” track (the tag disappears when you change the instruction with “Update this
  instruction”).
  - ★ band section instructions that chose a ★ range
  - The section instruction “Pattern range” (up to very rare)
  - The section instruction “Pattern variety”
  - The raising side (+1) of the section instruction “Arm height”
- “Widen to very rare patterns” and the ★ band choice for alternatives are gone.
- 「★」 and 「静」 (quiet) in marker names no longer have any effect (as before, they do not become part of the section name).
- Other section instructions, same swings and the density line can be used as they are.
- On a PC whose Windows display language is not Japanese, the screen becomes English after updating. To go back to Japanese, choose
  「日本語」 in “Setup” → “6. Language”.
- Where you wrote 「ドラム」 or 「歌」 in a marker name as part of another word (e.g. 「ドラムソロ」), it no longer works as a mark. To make
  it a mark, write it as a separate word, as in 「サビ ドラム」.

## v1.1.0

The way patterns are chosen is now a “lottery”, and ScoreSaber ranked maps were added to the pattern library. A bug that prevented maps
exported to Beat Saber from being uploaded to BeatSaver is also fixed. From v1.0.0 you can update directly from the app's “Update”
window (your work folder, settings and stem separation component are kept).

### What changed

**Patterns are now chosen by lottery**
- Which pattern is used where in the song is decided by a lottery seeded by the source audio. The same song always gives the same
  result, and rarer patterns appear in the more intense parts.
- The lottery also mixes in a few “wildcards” (patterns outside the top matches for the song's character). The ratio can be set in the
  Library window (default 10%).
- The first map at import, derived difficulties from Create difficulties, the section instructions “up to very rare patterns” and
  “★ band”, and signature moves are all chosen by the same lottery. Derived difficulties also get signature moves.
- The v1.0.0 way of choosing (by a score of how well a pattern fits the song's character) was dropped.

**Pattern library**
- Maps that are ranked only on ScoreSaber were added as a source of patterns (patterns now come from BeatLeader + ScoreSaber ranked
  maps).
- Pattern frequency can be chosen from five steps (standard, common, somewhat rare, rare, very rare). It can also be chosen for each
  derived difficulty in Create difficulties.
- If you try to regenerate with settings that leave few patterns, the app tells you before regenerating and asks whether to “regenerate
  anyway” (only once while the settings stay the same). Settings with fewer than 8 usable patterns cannot be used to regenerate.

**Create difficulties**
- Added “All” to the ★ band of each derived difficulty.
- The default pattern range of a derived difficulty is decided by the number of patterns the lottery can actually use. For easier
  difficulties, patterns from easier maps are used before borrowing patterns from maps with a higher ★.

**Export to Beat Saber**
- Fixed maps exported to Beat Saber being rejected with “Must be present” when uploaded to BeatSaver (the v3.2.0 difficulty files were
  missing required fields; the maps were playable in the game). If you upload a map exported with v1.0.0 to BeatSaver, export it
  again with v1.1.0.
- Difficulties without the export mark can now be exported if you check them (this used to stop).
- You are told when a folder with the same name already exists at the export destination. Choosing a different song folder also
  reloads the list of playlists.

**Other**
- Shift+1–4 (Shift+click for the part buttons) now plays only that part (it did not work before).
- In the window that asks how to regenerate, the reason is shown when “Changed parts only” would still change everything.
- The update window shows the free space needed. Hovering over a track's name shows a description.
- Fixed “☆” and “Delete” at the right end of the History window being pushed out of the window when a version had a long name (such as
  a version made with Create difficulties).
- Fixed mistakes in the on-screen descriptions. The section option “up to rare patterns” was renamed “up to very rare patterns” for
  consistency.

### Good to know when updating

- **The first regeneration after updating changes about 20–30% of the placements, even if you do not change any instructions.** This is
  because the way patterns are chosen changed; the hit timings (where notes are hit) do not change. The map from before the regeneration
  stays in History, so you can always go back. For parts you want to keep as they are, add 「固定」 to the clip name in NLM.
- Library settings, section instructions and Create difficulties settings made in v1.0.0 can be used as they are. With settings that
  leave few patterns, the window that warns you before regenerating may appear for the first time.
- The update download is about 264 MB. The drive with the app needs about 1.1 GB of free space, including extraction. One previous
  version is kept in “_previous_v1.0.0” inside the app folder.

## v1.0.0 (first public release)

Auto Note Plotter (ANP) is a Windows app that makes Beat Saber maps automatically. When you import a song, the first map is made, and
you can add a policy (**intent**) to each section and regenerate as many times as you like. The finished map can be exported straight to
Beat Saber, and because it is an NLM ([Non-Linear Mapper Oz-Co2 edition](https://github.com/Oz-Co-two/nlm-oz-co2)) project file
(.nlmf), you can also open it in NLM to touch it up and add lighting.

**No AI (trained models) is used to place notes.** Where to hit, and with which hand and in which direction to swing, are decided by
rules and calculation from “patterns” collected from BeatLeader ranked maps (short groups of a few swings that often appear in
human-made maps). Trained models are used only by the component that splits the song into four stems (Demucs) and the component that
estimates the ★ (nlm-rating).

For how to use it, see the [tutorial](tutorial.en.md).

### What it can do

**Importing songs**
- Choose an audio file (flac, wav, mp3, ogg, m4a, aac, opus, aiff, wma) and the app splits it into four stems (vocals, drums, bass and
  other), analyzes the tempo, lead-in and song structure (the same analysis as NLM), and makes the first map.
- During import you can choose the basic settings of the pattern library (below).

**Automatically made maps**
- Notes follow the vocal and drum hit timings, and the song's intensity, repeats and breaks.
- Sections with the same music repeat the same rhythm and swings (the second chorus is mirrored, for example), and short phrases
  continue mirrored, right then left.
- Left-right hand-offs, short back-and-forth runs, and “signature moves” using a rare pattern only once are also included.
- Where the vocal onsets wobble around the beat, uncertain vocal hit timings are pulled to beats where the kick or snare plays.

**Intent (instructions for each section)**
- Select a section on the timeline and add: source sounds (vocals, drums, bass, other instruments), density, hit on snare or kick,
  fill gaps, snap vocals to the beat, rest, doubles, swing speed, movement, spread, arm height, diagonals, turns, pattern variety,
  big moves, pattern range, ★ band, and signature moves.
- With “same swings”, you can repeat the same swings, or an arrangement with added notes, in sections that are far apart.
- With the density line, you can raise or lower the number of notes in the whole song, place by place.

**Regenerating and comparing**
- Regenerate either “changed parts only” (following the previous map) or “all”. You can also regenerate only a selected section.
- Every regeneration is kept in History, and you can go back to an earlier version. You can make “alternatives” for a section, compare
  them, and pick one.
- You can watch the map in NLM's 3D view while listening to the song and its four stems. For each section you can check how close it is
  to human maps and where it breaks down.

**Pattern library**
- For each song, you can narrow down the ranked maps that patterns are taken from by upload year (each year can be chosen; there is also
  an automatic setting), ★ band, pattern frequency and placement difficulty.

**Making difficulties (Create difficulties)**
- From the base difficulty, the app makes the difficulties above and below it all at once (thinning notes for lower ones, adding notes
  for higher ones). Repeats of sections with the same music are kept consistent in the other difficulties too.
- For each difficulty it estimates the ★ and decides the NJS and the jump distance (JD) from the ★, BPM and difficulty. You can also
  use the NJS you set in the 3D view as the base.

**Exporting to Beat Saber**
- Set the song information, cover image and difficulties to export, and export directly to Beat Saber's song folder. The song is also
  added to the app's playlist.
- Optionally, the volume of quiet songs can be raised automatically to the level common in custom songs.

**Watching your replays**
- Replays recorded by the BeatLeader mod open in the BeatLeader replay app (included with the app).
- The panel at the bottom left of the app keeps the map and the replay at the same playback position, so you can add instructions while
  watching where the play struggled or broke down.
- The replay list has “this song” and “all history”. Marks show the ★, misses, bad cuts and plays that were quit midway.

**Going back and forth with NLM**
- Clips you touched up in NLM are kept when you regenerate in the app. For places you did not touch but want to keep, add 「固定」 to the
  clip name.

**App updates**
- At startup the app checks for a new version, and you can download it and switch to it from the “Update” window (if it fails, the app
  goes back to the previous version).

### Requirements

- Windows (64-bit). Tested on Windows 11.
- Stem separation component: the first time you start the app, it is downloaded and installed from inside the app (GPU version, for PCs
  with an NVIDIA graphics card, about 3.1 GB / CPU version about 0.5 GB). After installation it works without an internet connection.
- Work folder: about 100 MB per song.
- NLM (optional): for touching up and lighting. The app works without it.
- BeatLeader mod (optional): for watching your replays.

### Good to know

- Songs whose tempo changes midway are not supported yet.
- Because the app is not signed, “Windows protected your PC” may appear the first time you start it (click “More info” → “Run anyway”).
- The ★ is a local approximation of BeatLeader's calculation (PPv4.1). It can differ from the official ★ by a few percent.
- In replays, the jump distance (JD) is the one you played with (separate from the JD of the app's map).

### License

GPLv3 ([LICENSE](../LICENSE)). The included components and their licenses are listed in
[THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

### Acknowledgements

Built on NLM (Non-Linear Mapper Oz-Co2 edition)'s 3D view and song analysis; BeatLeader's ranked maps, ★ calculation and replay app
(BeatSaber-Web-Replays); BeatSaver; Demucs; and ArcViewer.
