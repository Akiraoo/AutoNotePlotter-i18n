# Tutorial: from your first song to playing it in Beat Saber

日本語: [tutorial.md](tutorial.md)

This tutorial walks you through Auto Note Plotter (ANP) step by step: import a song, decide a policy (intent), regenerate the map,
export it so you can play it in Beat Saber, and fix it while watching your replays.
The text matches v2.1.1 (some pictures are from earlier versions, so version numbers and ★ values may differ). If you updated from v1.x, also read
[“The first regeneration after updating” in chapter 12](#the-first-regeneration-after-updating).

> **About the pictures**
> The song in the pictures is a “Demo Song” made for this tutorial. (The pictures of importing, choosing a song and replays also show
> the same demo song imported under other names, “Demo Song 2” and “Demo Song 3”.)
> The pictures were taken in a browser. In the app, the window also has a frame (title bar). Pictures of the whole screen were taken in
> a window 1920 pixels wide (display size 125%) and scaled down. In a narrower window, the top bar wraps onto two rows.
> The pictures of installing, moving the work folder and updating the app show content made up for the explanation. The replays (player
> “Player”) were also made up for the explanation, to match the demo song's map.
> In the pictures of the section check, the white box is the tooltip that appears when you hover the mouse, drawn on top of the picture.
> The export destination, the replay location and the audio file locations have been rewritten in the pictures.

## Contents

0. [How this app works](#0-how-this-app-works)
1. [Installation and first setup](#1-installation-and-first-setup)
2. [The screen at a glance](#2-the-screen-at-a-glance)
3. [Import a song](#3-import-a-song)
4. [Watch and listen to the map](#4-watch-and-listen-to-the-map)
5. [Intent: set a policy for each section](#5-intent-set-a-policy-for-each-section)
6. [Regenerate, go back to an earlier version, alternatives](#6-regenerate-go-back-to-an-earlier-version-alternatives)
7. [Change the density and difficulty](#7-change-the-density-and-difficulty)
8. [Make other difficulties (Create difficulties)](#8-make-other-difficulties-create-difficulties)
9. [Export to Beat Saber](#9-export-to-beat-saber)
10. [Watch your replays](#10-watch-your-replays)
11. [Finish in NLM](#11-finish-in-nlm)
12. [Settings, moving the work folder, updates](#12-settings-moving-the-work-folder-updates)
13. [Troubleshooting](#13-troubleshooting)

---

## 0. How this app works

Auto Note Plotter is an app that makes Beat Saber maps automatically. It works in two stages.

1. **Understand the song**: the app splits the song into four stems (vocals, drums, bass and other) and finds where the vocals come
   in, where the drums hit, where the song builds up and where the same music repeats.
   These are the hints for when to place notes.
2. **Place notes**: where each note goes, which hand cuts it and in which direction are decided by rules and calculation, combining
   **“patterns” collected from BeatLeader and ScoreSaber ranked maps** (groups of a few swings that often appear in human-made maps).
   **No AI (trained model) is used to place notes.**
   The pattern of each bar is taken from places in ranked maps where the music moves in a similar way (melody, other instruments,
   drums): the **reference pattern table**.
   Bars where no similar place is found are chosen by a **lottery** seeded by the source audio. The same song always gives the same
   result, however many times you make it ([chapter 7](#how-patterns-are-chosen)).
   Doubles (two notes cut with both hands at the same time) are placed where the drum sound chosen for each song plays (the snare for
   most songs).
   Where the music repeats right away (such as the second time through the same phrase), the second time is placed as a mirror of the
   first ([chapter 4](#4-watch-and-listen-to-the-map)).

Trained models are used only in the two components below. Neither of them makes maps.

| Component | What it does |
|---|---|
| Stem separation component (Demucs, PyTorch) | Splits the song into four stems (to understand the song) |
| Star rating component (nlm-rating) | Estimates the difficulty (★) of the finished map with the same calculation as BeatLeader (it uses the trained model that is part of BeatLeader's calculation as is) |

The way to use this app is to **add your own policy to the automatic map and regenerate it**. Add instructions (**intent**) to
sections, such as “follow the drums here”, “more doubles in the chorus to make it flashy” or “rest here”, and the app recalculates the
map to follow them.
The map is saved as a project file (.nlmf) of NLM ([Non-Linear Mapper Oz-Co2 edition](https://github.com/Oz-Co-two/nlm-oz-co2)), so you
can also open it in NLM to touch it up and add lighting.
After playing in Beat Saber, you can watch your BeatLeader replays next to the map to find places you want to fix
([chapter 10](#10-watch-your-replays)).

---

## 1. Installation and first setup

### Installation

1. Download `AutoNotePlotter-<version>-win-x64.zip` from the [releases page](https://github.com/Oz-Co-two/AutoNotePlotter/releases/latest) (about 230 MB).
2. Extract it anywhere you like. There is no installer. You can move the extracted folder somewhere else later.
3. Double-click `AutoNotePlotter.exe` in the folder.

> The first time you open it, Windows may show “Windows protected your PC”. This is because the app is not signed.
> Click “More info”, then “Run anyway”.

### The setup window

The first time you open the app, the **setup window** opens. Go through it from top to bottom.

![The setup window (first start)](images/tutorial-en/01-setup-first.png)

| No. | Name | What it does |
|---|---|---|
| ① | How this app works | The same explanation as [chapter 0](#0-how-this-app-works) |
| ② | 1. Work folder | The folder where generated maps (.nlmf) and the separated stems are saved. Each song uses about 100 MB. Choose a folder with “Choose folder…” and click “Use this folder” |
| ③ | GPU version / CPU version | The type of stem separation component. The line above shows this PC's graphics card and the recommended type |
| ④ | Install location | The folder for the stem separation component (inside the work folder at first) |
| ⑤ | What is downloaded | For each component: what it is for, the download source, the download size and the installed size |
| ⑥ | Check before installing | The download size, the space used after installing, the install location and the free space on that drive |
| ⑦ | Install | Available once the work folder is set |
| ⑧ | 3. Star rating component | Included with the app, so there is nothing to install |
| ⑨ | 4. Pattern library | Included with the app (patterns collected from BeatLeader and ScoreSaber ranked maps, and the reference pattern table; number of songs and build date) |
| ⑩ | 5. NLM | If you have NLM, choose the location of `NonLinearMapper.exe`. The app works without it |
| ⑪ | 6. Language | The screen language ([“Screen language” in chapter 12](#screen-language)) |
| ⑫ | Start | Available when everything is ready. Anything still missing is shown on its left |

> At first, the screen language follows the Windows display language (Japanese on a Japanese Windows, English otherwise). You can switch
> it with ⑪.

### Install the stem separation component

| Type | Download | Installed | Time to separate a 4-minute song |
|---|---|---|---|
| GPU version (if you have an NVIDIA graphics card) | about 3.1 GB | about 5.0 GB | about 1 minute |
| CPU version | about 0.5 GB | about 1.0 GB | about 5 minutes |

Check the sizes in ⑥, then click “Install”. The download sources are PyTorch, PyPI (the official distribution site for Python
components) and Hugging Face (the official distribution site for trained models).

![Installing the stem separation component](images/tutorial-en/02-setup-installing.png)

| No. | What it shows |
|---|---|
| ① | The current step (6 steps in all: prepare Python → download → check that nothing is damaged → install → download the trained model → test run) |
| ② | Progress and the amount downloaded so far |
| ③ | Pause (resume later) |

- If you pause, or even close the app, you can **resume** the installation the next time you open it (parts already downloaded are
  not downloaded again).
- Once installed, it works without an internet connection.

When everything has a ✓, click “Start” (⑦ in the picture below).

![The setup window when everything is ready](images/tutorial-en/03-setup-ready.png)

| No. | What it shows |
|---|---|
| ① | Work folder (free space, “Move work folder…”) |
| ② | Stem separation component (installed, “Reinstall…”, “Remove component…”) |
| ③ | Star rating component |
| ④ | Pattern library (patterns from BeatLeader and ScoreSaber ranked maps, the reference pattern table; number of songs and build date) |
| ⑤ | NLM location |
| ⑥ | Screen language |
| ⑦ | Start |

- “Remove component…” removes the stem separation component (to free up space, or to install it again). After removing it, you cannot
  import new songs until you install it again.

> **Every time it starts**, the app checks that the work folder, the stem separation component, the star rating component and the
> pattern library (including the reference pattern table) are all there.
> If something is missing, the setup window opens and the “Setup” button in the top bar changes to “⚠ Setup incomplete”.

---

## 2. The screen at a glance

![The whole screen](images/tutorial-en/04-overview.png)

| No. | Name | What it is for |
|---|---|---|
| ① | Top bar | Buttons to choose, import, regenerate and export songs, and more (table below) |
| ② | Timeline | Tracks along the song's time: sections, song structure, intent, the density line, the generated map and more. The “Overview” track at the bottom is a map of the whole song; “✂ Trim song end” to its left cuts off the end of the song ([chapter 4](#trim-the-end-of-the-song)) |
| ③ | Right panel | Instructions for the selected section ([chapter 5](#5-intent-set-a-policy-for-each-section)) |
| ④ | 3D view | The generated map plays here, looking much like Beat Saber. Playback and sound controls are at the top, view settings at the top left, and the ★ and the output file name at the top right (“The 3D view” below) |
| ⑤ | Instructions / Replays | The list of instructions added to sections. ▶ plays that section, and “Edit” and “Delete” change it. Switch the header to “Replays” to watch your replays in sync with the map ([chapter 10](#10-watch-your-replays)) |
| ⑥ | Status bar | Shows what is happening, the display size and help for the controls |

You can drag the border between the tracks and the 3D view, the border between the instructions and the 3D view, and the width of
the right panel (double-click a border to reset it).

Hover over a track name in the left column of the timeline (“Sections”, “Song structure”, “Generated map” and so on) to see what that
track shows.
Click the “Edit”, “Analysis” and “Compare” headings to fold or unfold all the tracks under them.

### Top bar

![The top bar](images/tutorial-en/05-topbar.png)

| No. | Button | What it does |
|---|---|---|
| ① | Version (v2.0.0) | The app version and updates ([chapter 12](#updating-the-app)) |
| ② | Song name | Opens the “Choose a song” window (Ctrl+O; “Choose a song” below) |
| ③ | + Import song | Imports a new song ([chapter 3](#3-import-a-song)) |
| ④ | Density & difficulty | The target density and tech level of this song (the target density and a tech level other than 0 are shown on the button, e.g. “Density & difficulty · tech +1”; [chapter 7](#7-change-the-density-and-difficulty)) |
| ⑤ | Create difficulties | Makes other difficulties such as Expert and Hard ([chapter 8](#8-make-other-difficulties-create-difficulties)) |
| ⑥ | View | The difficulty shown on the timeline, in the 3D view and in the ★ |
| ⑦ | − / + | Zoom the timeline out / in (remembered for each song) |
| ⑧ | ↶ / ↷ | Undo / redo |
| ⑨ | Regenerate | Regenerates the map with your instructions ([chapter 6](#6-regenerate-go-back-to-an-earlier-version-alternatives)) |
| ⑩ | History | Goes back to a version you made before |
| ⑪ | Open in NLM | Opens the generated map in NLM (only when the NLM location is set) |
| ⑫ | Replays | The list of replays you played in Beat Saber ([chapter 10](#10-watch-your-replays)) |
| ⑬ | Export to Beat Saber | Exports the map in a form you can play in Beat Saber ([chapter 9](#9-export-to-beat-saber)) |
| ⑭ | Setup | The setup window (settings, moving the work folder, screen language; [chapter 12](#12-settings-moving-the-work-folder-updates)) |
| ⑮ | Quit | Quits the app |

### The 3D view

![The 3D view](images/tutorial-en/05b-3d-window.png)

| No. | Where | What is there |
|---|---|---|
| ① | Top row (playback and sound) | ▶ (play/stop), the current time and beat, Vocals / Drums / Bass / Other (turn each stem on or off; Shift+click plays only that stem), Music (the song volume; lower it to hear the hit sounds better), and turning hit sounds on or off with “Test”. In a narrow window, the detailed hit sound settings (Sound type, Left/right, Volume, Offset) are grouped under “Sound ▾” |
| ② | Top left (3D view settings) | Camera, Height, Zoom, Dist. (eye position), NJS, JD and Reaction (time from when a note appears until it reaches you). Click the heading to fold it. Changing these does not change the map (except “Use for the map” under NJS; [chapter 8](#njs-and-jump-distance)) |
| ③ | Top right | The ★ estimate of the generated map and its breakdown (Pass, Tech, Acc), the output file name, and notices about instructions or changes not yet in the map ([“Notices when something is not in the map yet” in chapter 6](#notices-when-something-is-not-in-the-map-yet)) |

### Choose a song

Click the song name in the top bar, or press Ctrl+O, to open the “Choose a song” window.

![The Choose a song window](images/tutorial-en/05c-song-picker.png)

| No. | What it does |
|---|---|
| ① | Type in “Search by title or artist” to narrow down the list (upper and lower case, and full-width and half-width characters, count as the same) |
| ② | Choose the order: “Recent”, “Name” or “Updated” |
| ③ | Click “Archive” on a row to hide that song from the usual list (the files are not moved) |
| ④ | Check “Archive” to show the archived songs; “Restore” brings one back |

### About saving

There is no save button. Instructions and settings are saved automatically when you change them (Ctrl+S saves right away).
The map (.nlmf) is written when an operation such as regenerating, creating difficulties or exporting finishes.

### Common controls

| Control | What happens |
|---|---|
| Space | Play / stop |
| 1–4 | Turn vocals, drums, bass and other on or off |
| Shift+1–4 | Play only that stem (the same as Shift+clicking a stem button in the 3D view) |
| 0 | Play all stems |
| ← / → | Back / forward 5 seconds (1 second while holding Shift) |
| Home | Go to the start of the song |
| Wheel | Move sideways through the song |
| Ctrl+Wheel | Zoom in / out |
| Shift+Wheel | Scroll the tracks up and down |
| Drag on the tracks | Select a section (snaps to bar starts; Alt snaps to beats, Shift adds to the selection) |
| Click | Jump there |
| Ctrl+Z / Ctrl+Y | Undo / redo |
| Ctrl+O | The “Choose a song” window |
| Ctrl+S | Save now (normally saved automatically) |
| Esc | Clear the selected section and so on |

If the text on the screen is too large or too small, change it with “Display size” at the bottom right. Hover over the control help
at the bottom of the screen for more details.

---

## 3. Import a song

Click “+ Import song” in the top bar.

![Choosing the audio file](images/tutorial-en/06-import-pick.png)

| No. | What it does |
|---|---|
| ① | The location of the audio file (you can also paste a path copied with Explorer's “Copy as path”) |
| ② | Choose… (opens a file chooser) |
| ③ | Read (reads the audio at the location in ①) |

You can use flac, wav, mp3, ogg, opus, aiff and more (m4a, aac and wma need ffmpeg). After the app reads the file, a confirmation
screen appears.

> Audio on a network location (a path starting with `\\`) is copied into the work folder before use (so that it also plays when the
> project is opened in NLM).

![Checking the song name and cover](images/tutorial-en/07-import-confirm.png)

| No. | What it does |
|---|---|
| ① | Audio information (length and format. The song name and artist come from the audio tags) |
| ② | Name (the name of the saved file and of the folder for the separated stems) |
| ③ | Song name, Artist |
| ④ | BPM, Lead-in (if left empty, the song analysis decides them. You can fix them later in NLM) |
| ⑤ | Cover image (an image in the same folder as the audio, None, Other image…, or paste a copied image) |
| ⑥ | Import |

When you click “Import”, the work starts and the window changes to the **basic settings**. Here you decide the **density and
difficulty** (tech level and target density) of the first map.
If you are not sure, keep the defaults (tech level “0 Normal”, target density “Auto”). You can change them later in the “Density &
difficulty” window ([chapter 7](#7-change-the-density-and-difficulty)).

![Basic settings (density and difficulty)](images/tutorial-en/08-import-settings.png)

| No. | What it shows / what it does |
|---|---|
| ① | Import progress (stem separation and song analysis continue while you choose the basic settings) |
| ② | The pattern database and the reference pattern table (whether they can be used, and their build date) |
| ③ | Tech level (6 level buttons and a table of what changes at each level; [chapter 7](#tech-level)) |
| ④ | Target density (“Auto”, “Match a ★ band”, “Notes per second directly”; [chapter 7](#target-density)) |
| ⑤ | Make with these settings |

> The basic settings start from the defaults every time you import (the choices for the previous song are not remembered).
> “Reset to new-song defaults” goes back to the defaults, and “Stop importing” cancels the import.

When you click “Make with these settings”, the import goes through its steps.

![Import progress](images/tutorial-en/09-import-progress.png)

| No. | What it shows |
|---|---|
| ① | The song being imported and the elapsed time |
| ② | The steps (Separate stems → Song analysis → Make the source project → Wait for basic settings → Make the first map; ✓ = done, ● = now) |
| ③ | What the current step is doing |
| ④ | The basic settings you chose (target density and tech level. You can change them with “Change settings” until the first map starts) |
| ⑤ | Show log / Cancel |

A 4-minute song takes about 2 minutes with the GPU version and about 6 minutes with the CPU version (the song analysis runs at the same
time as stem separation; the confirmation screen also shows an estimate. The demo song took about 30 seconds).
The import continues even if you close the window (the “+ Import song” button at the top shows the progress).
When it finishes, the new map opens.

> The song analysis decides the tempo (BPM), the lead-in and the song structure (Intro, Verse, Chorus…). If section names or borders
> are off, open the project in NLM, fix the markers and save. The fix takes effect from the next regeneration.
> When you import with the screen in English (or any language other than Japanese), section names are written in English (Intro,
> Verse, Pre-chorus, Chorus, Interlude, Bridge, Outro). If you import with the Japanese screen, they are written in Japanese.

---

## 4. Watch and listen to the map

- Press ▶ at the top of the 3D view (or Space) to play. The map flows in the 3D view and you hear the hit sounds.
- The “Vocals”, “Drums”, “Bass” and “Other” buttons turn each stem on or off. Hold Shift while clicking a button (or press Shift+1–4)
  to play only that stem (0 brings them all back). With drums only, you can hear whether the notes follow the drums.
- The notes appear on the “Generated map” track of the timeline. The “Sections” track shows the song structure, and the “Song
  structure” track shows where the same music repeats (same letter = same music).
  The gold “Sig” marks on the “Generated map” track are **signature moves**: places where a rare pattern is used only once.
- The thin colored strips at the bottom edge of the “Generated map” track mark **places where the same music repeats**. The app gives
  the same music the same swings.
  The tag “Model” is the first occurrence (dark color), “Same” is placed the same way as the model (light color), and “Mirror” is the
  model mirrored left to right (diagonal stripes), e.g. “Auto1 Model”.
  Hover over a strip to see the group name, the number of bars and the other occurrences in the group. Click it to select that
  occurrence's section (Shift adds it to the selection).
- Where the music repeats right away (such as the second time through the same phrase), the second time is placed as a mirror of the
  first, with the hands swapped (**repeat sets**).
  Where only the end of the second time is arranged differently, it is mirrored up to the point where it still matches.
- Doubles are placed where the drum sound chosen for each song plays (the snare for most songs).
- The ★ at the top right of the 3D view is an estimate of the generated map's ★ (an approximation of BeatLeader's ★, not an official
  value).
  The small numbers next to the ★ are its breakdown (the three parts that make up BeatLeader's ★; hover over them for an explanation).
  **Pass** = how hard it is to pass (speed and amount of swings in the hardest few seconds), **Tech** = how technical the swings are
  (awkward wrist angles and body twists), **Acc** = how hard it is to get accuracy. In a narrow window they wrap below the ★.
- Changing the NJS in the 3D view settings does not change the map (only how it looks). To use it for the map, turn on “Use for the
  map” ([chapter 8](#njs-and-jump-distance)).

### Trim the end of the song

If silence or quiet sound goes on for a long time after the last note, you can cut it off. Click “✂ Trim song end”, to the left of
“Overview” at the bottom of the timeline, to open a window with the waveform of the end of the song.

- You can choose where to cut in three ways (the yellow line on the waveform is the cut). **Where it gets quiet** = where only quiet sound is
  left compared with the loud parts of the song. **After the last note** = the number of seconds you choose after the last note in any
  difficulty. **Set by hand** = drag the line, or type a time (e.g. 3:05.2).
- **Fade-out** gradually lowers the volume up to the cut (0–5 seconds). “▶ Hear the end” (Space) lets you listen before you decide.
- Click “Trim” to shorten playback here and the song exported to Beat Saber. The timeline after the cut gets darker, and the button
  changes to “✓ End trimmed”. The original audio file is not changed.
- Click the button again to change the cut or to “Restore original length”. You can't cut earlier than 2 seconds after the last note.
- When you regenerate a trimmed song, no new notes are placed later than 2 seconds before the cut (parts you edited in NLM and clips
  with 「固定」 or #keep stay).
- It is stored the same way as “Trim song end” in NLM, so a trim made in one app also shows in the other. If you moved the Music
  segments of the song in NLM, trim it in NLM.

---

## 5. Intent: set a policy for each section

### Select a section and add instructions

**Drag** on the timeline tracks to select a section, then choose instructions in the right panel. Anything you do not press stays on
auto.

![A selected section with instructions](images/tutorial-en/10-directive.png)

| No. | Name | What it does |
|---|---|---|
| ① | Selected section | The section you selected by dragging on the tracks (it snaps to bar starts) |
| ② | Selected section panel | ▶ Play selection, Zoom to selection, Clear selection, Regenerate this section, Make alternatives |
| ③ | Preset buttons | Flashy −1 to +2, Difficulty −2 to +2 (each sets several instructions at once), All auto |
| ④ | Where to hit | See the table below |
| ⑤ | How to place | See the table below |
| ⑥ | Add to selection | Adds the instructions to the section (also “Update this instruction”, “Delete” and “Cancel”) |
| ⑦ | Instructions | The list of added instructions. They also appear on the “Intent” track |

Instructions take effect when you regenerate ([chapter 6](#6-regenerate-go-back-to-an-earlier-version-alternatives)).

Added instructions appear in the upper row of the “Intent” track. Drag an end to change the length, or drag the middle to move it (it
snaps to beat starts; with Alt, to bar starts).
Ordinary instructions cannot overlap each other (the lower row of the “Intent” track holds the occurrences of “Same swings”).

**Where to hit**

| Instruction | Values | Meaning |
|---|---|---|
| Source sounds | Vocals / Drums / Bass / Other instruments / Vocals + Drums | Which sounds to take hit timings from (auto = vocals where there are vocals, drums and instruments elsewhere). You can combine any of Vocals, Drums, Bass and Other instruments (press again to remove one) |
| Density | −2 to +2 | Number of notes (−2 = at most one per beat … +2 = down to 1/4 beats) |
| Hit on snare | 1 strong / 2 all, doubles | Always put a note on snare hits (the “tak” drum) |
| Kick accents | 1 downbeats, strong / 2 all strong kicks | Turn strong kick hits (the “boom” drum) into double downswings |
| Fill gaps | On | Where there are no notes for a beat or more, add drum and instrument hits |
| Snap vocals | Snap / Don't snap | For places where the vocal timing feels off the beat. An uncertain vocal hit is moved to the neighboring grid step if a kick or snare sounds there (no notes are added). Not pressed = snap weakly only where the vocals scatter off the grid |
| Rest | On | No notes in this section |
| Keep as is | On | Keep the notes of the previous map as they are (protects places you touched up in NLM) |

**How to place**

| Instruction | Values | Meaning |
|---|---|---|
| Doubles | −1 to +2 | Fewer / more places cut with both hands at the same time |
| Speed limit | −1 / +1 | The shortest interval between swings of the same hand (−1 = no fast streams. A double with another hit right next to it becomes a single note) |
| Movement | −1 to +2 | How far the arm moves per swing |
| Spread | −1 / +1 | Keep to the inner 2 columns / use all 4 columns |
| Hands apart | Less / More | Fewer / more places where both hands open outward at the same time (in a double, the left hand at the left edge and the right hand at the right edge; or both hands in the outer columns within 1 second). Not pressed = normal |
| Arm height | Lower | Fewer top-row notes |
| Diagonals | −1 / +1 | Fewer / more diagonal swings |
| Side swings | −1 / +1 / +2 | No / more / as many as possible swings cut straight sideways (← →). Not pressed = follows the tech level ([“Tech level” in chapter 7](#tech-level); a few at +3, none below that). To make a “sideways just here”, hold Alt and drag on the tracks to select a single beat, then add +2 |
| Double angles | −1 / +1 | Avoid / allow doubles whose two directions differ by 45° or 135° (such as ↓ with ↘). Not pressed = follows the tech level (a few from +2, avoided below that) |
| Turns | −1 / +1 | Mostly straight up-and-down swings / more swings that turn 45° |
| Big moves | On | Allow a few arm crossings, big jumps and so on |
| Tech level | −2 simpler / −1 simpler / +1 livelier / +2 livelier | Raise or lower the swing turns and movement of this section from the song's tech level ([chapter 7](#tech-level)) (the pattern source maps and pattern rarity do not change). The panel shows it like “(song 0 Normal → +1 Slightly lively)”. Not pressed = same as the whole song. Added to an occurrence of a same-music section (the strips at the bottom edge of the “Generated map” track), it applies to all occurrences of the group |
| Signature move | Exclude / Include | Leave out or put in a once-only rare sequence (a signature move) |

Scroll the right panel down to see the rest of “How to place” (Hands apart to Signature move).

![The rest of the instruction panel (Hands apart, Tech level)](images/tutorial-en/10b-directive-more.png)

| No. | Name | What it does |
|---|---|---|
| ① | Hands apart | Fewer (Less) / more (More) places where both hands open outward at the same time |
| ② | Tech level | Raises or lowers the tech level for this section only. When you press a button, the panel shows the song's level → this section's level (in the picture, “+1 livelier” gives “(song 0 Normal → +1 Slightly lively)”) |

When you are done, add them to the section with “Add to selection” at the bottom (⑥ in the earlier picture).

### Tags when an instruction did not work

- When “Density +1” or “Density +2” could not add notes, after regenerating the reason (e.g. not enough vocal notes) and how to add
  more (e.g. add Drums, Bass or Other instruments to “Source sounds”) are shown in the Instructions list, on the tracks and in the
  instruction panel.
- Instructions from earlier versions that this version removed (“Pattern range”, “Pattern variety”, the raising side of “Arm height”,
  the ★ band) are shown in the Instructions list and on the “Intent” track with the tag “Removed instructions (no effect now)”.
  If you do not need one, click “Delete”. To turn it into another instruction, click “Edit”, choose in the panel and click “Update this
  instruction” (the tag disappears).

### Same swings

When you want **the same music to get the same swings**, such as a chant in the chorus, use “Same swings”. Sections that share a group
name (e.g. “chant”) get the same hit timing and the same placement every time. With “Arrange”, the 2nd, 4th… occurrences get a
version with more notes.
“Repeated highlights” in the right panel shows candidates that could become same swings.

> Even without instructions, the app finds where the same music repeats and gives it the same swings (the colored strips at the bottom
> edge of the “Generated map” track; [chapter 4](#4-watch-and-listen-to-the-map)).
> Use “Same swings” when you want places you chose to be clearly the same.

### Density line

The “Density line” track is a line along the song that makes all the notes denser or sparser (50–200%). It also applies where a
“Density” section instruction is added. The shade of blue in the background is the notes per second in each bar of the current map.
Bars where you changed the density line but have not regenerated yet are hatched in orange.

![The density line](images/tutorial-en/11-amount-line.png)

| No. | What it shows |
|---|---|
| ① | The “Intent” track (added instructions) |
| ② | The “Density line” track (marks at 200%, 150%, 100% and 50%) |
| ③ | The “Generated map” track (a clip for each section, and the gold “Sig”) |
| ④ | Points of the density line (in this example 80% → 120% → 100%) |

| Control | What happens |
|---|---|
| Double-click | Add a point |
| Drag | Move a point |
| Right-click | Switch the point type (change in a step at this point / change smoothly) or delete the point |
| “Clear all” in the track header | Delete all points of the density line (it is under the “Density line” track name; you can undo it) |

---

## 6. Regenerate, go back to an earlier version, alternatives

### Regenerate

Click “Regenerate” in the top bar to regenerate the map with your instructions (it depends on the song length and your PC, but it
usually takes a few seconds to a few tens of seconds). The app asks how much to regenerate.

![The window that asks how to regenerate](images/tutorial-en/12-generate-ask.png)

| No. | Choice | What it does |
|---|---|---|
| ① | Reason (notice at the top of the window) | Shown only when the whole song changes even with “changed parts only” (see the list below; the picture is an example after changing the “Density & difficulty” settings) |
| ② | Regenerate changed parts only | Makes only the parts whose instructions changed anew; the rest follows the previous map (usually choose this) |
| ③ | Regenerate all | Makes the whole song anew (also choose this to bring a song you made before fully up to a new version's method) |
| ④ | Cancel | Does not regenerate |

In the following cases, the app cannot follow the previous map even if you choose “Regenerate changed parts only”, so the whole song
changes. The top of the window then shows the reason, beginning with *This time the whole song changes even with “changed parts
only”*.

- After you change song-wide settings such as “Density & difficulty” (target density, tech level)
- When the generation method has been updated (for example, the first regeneration after updating the app; the reason says “The
  generation method has been updated”)
- When the previous version is unknown (for example, there is no history)

Hold Shift while clicking “Regenerate” to regenerate everything without being asked. To regenerate only one section, select it and
click “Regenerate this section” in the right panel.

While the map is being regenerated, a progress window appears in the middle of the screen.

![The window while regenerating](images/tutorial-en/13-generating.png)

| No. | What it shows / what it does |
|---|---|
| ① | What is being regenerated |
| ② | Progress (estimated from how long the last regeneration took) |
| ③ | The last line of the log (the log is in Japanese) |
| ④ | Stop (keep the previous map): goes back to the map from before the regeneration |
| ⑤ | Continue in background (hides the window so you can keep working) |

When it finishes, the result of the regeneration appears (number of hit timings, where the patterns came from, places that followed the
previous map, places edited in NLM, and so on).

![The regeneration result](images/tutorial-en/13b-generate-result.png)

> The regeneration report is always written in Japanese, whatever the screen language (because the next regeneration reads it back).
> On a screen in any language other than Japanese, the first line says so: “This report is written in Japanese (it is not translated
> because the next regeneration reads it back).” The window title and the parts outside the report are in your language.

### Notices when something is not in the map yet

When something is not in the map yet, a notice appears at the top right of the 3D view. Click “Regenerate” in the notice to
regenerate right away. “Later” folds it into a small tag (the tag stays while something is still not in the map).

| Notice | When it appears |
|---|---|
| ⚠ Some intents are not in the map yet | You changed instructions but have not regenerated yet |
| ⚠ Some changes are not in the map yet | The generation method has been updated, or you changed song-wide settings such as “Density & difficulty” (regenerating changes the whole song) |
| ⚠ Derived difficulties were made differently from the base | You regenerated the base, but difficulties made with Create difficulties ([chapter 8](#8-make-other-difficulties-create-difficulties)) still use the old method. Regenerating them with “Create difficulties…” brings them in line |

This notice also appears when part of the song is still made with the old method after a “#fromhere” marker or “Regenerate this
section”.

### Go back to an earlier version (History)

“History” in the top bar lists the versions you have regenerated.

![History](images/tutorial-en/14-history.png)

| No. | What it shows / what it does |
|---|---|
| ① | Also restore the intent (when checked, the instructions also go back to those of that version. By default only the map is restored) |
| ② | The current version |
| ③ | View (see that version on the tracks and in 3D), Restore, Report (in Japanese), ☆ (keep mark), Delete |
| ④ | The ★ of that version |

### Alternatives

Select a section and click “Make alternatives” in the right panel to make several alternatives with different patterns for that
section. Click a row to see that alternative on the tracks and in 3D.
To change how much the swings turn and move, use the “Tech level” section instruction instead.

![Alternatives](images/tutorial-en/15-candidates.png)

| No. | What it shows / what it does |
|---|---|
| ① | Table of alternatives (for the current map and each alternative: Notes, Dbl (doubles), Same (notes placed the same as now), Diag, Top (top row), Move, Parity, Warn, ★) |
| ② | ▶ Play section, Use alt 2 (choose the alternative you are viewing), Keep section |
| ③ | Make more alternatives |
| ④ | Cancel (keep the current map) |
| ⑤ | The alternative you are viewing (the timeline gets an orange border) |
| ⑥ | Messages |

- When you choose an alternative, for example with “Use alt 2”, the instruction “alt k” is added to the section (it appears in the
  Instructions list and on the “Intent” track). Undo with Ctrl+Z, or delete the instruction, and the next regeneration goes back to
  the default method.
- If you turn on “Keep section” when you choose, `#keep` is added to the names of the section's clips, and the section's notes stay as
  they are even when you regenerate everything ([chapter 11](#11-finish-in-nlm)).

---

## 7. Change the density and difficulty

Click “Density & difficulty” in the top bar to set this song's **tech level** and **target density**. The settings take effect from
the next regeneration (they are saved in the work file, and you can undo them with Ctrl+Z).

![The Density & difficulty window](images/tutorial-en/16-library.png)

| No. | Item | Meaning |
|---|---|---|
| ① | Pattern database, reference pattern table | Whether the ranked map data used for patterns and the reference pattern table can be used (and their build date). If not, the reason is shown and you cannot regenerate (check it in “Setup”) |
| ② | Tech level | Choose from the 6 level buttons (“Tech level” below) |
| ③ | Changes at this level | A table of what changes from level 0 at each level (for reference only; “Tech level” below) |
| ④ | Pattern set | Which maps patterns are taken from and how rare they are, for each level (“Pattern source maps and pattern rarity” below) |
| ⑤ | Target density | The target number of notes per second (“Target density” below) |
| ⑥ | Apply | “Cancel” closes the window without changes. “Reset to new-song defaults” goes back to tech level “0 Normal” and target density “Auto” |

- Patterns are collected from BeatLeader ranked maps and from ScoreSaber ranked maps that are not on BeatLeader (ranked difficulties
  only; they are not narrowed down by ★ or by year).
- The ★ depends mostly on the number of notes. Changing the tech level hardly changes the ★. To make a map harder or easier, use the
  target density, the density line, the “Density” section instruction and Create difficulties.
- The button in the top bar shows the target density and a tech level other than 0, like “Density & difficulty · tech −1”.

### Tech level

Choose from 6 levels how much the swings turn and how far the hands move in the whole song.

The table below the level buttons (“Changes at this level”) shows what is removed and what is added at each level compared with
0 Normal (the base level).
▼ bluish text = fewer, ▲ orange text = more / a few, ▲ dark orange = included, gray text = none / avoided, “—” = same as level 0.
Hover over a row name or a cell for an explanation. The table is for reference only; you choose with the level buttons above it. The
column of the selected level has a light green band from the button to the bottom of the table.

| Level | What happens |
|---|---|
| −2 Very simple | In addition to −1, doubles are kept in the same row |
| −1 Simple | Less movement, fewer top-row downswings and fewer repeated top rows |
| 0 Normal | Default (no side swings or skewed doubles) |
| +1 Slightly lively | More movement and more height differences in doubles (and a few big turns) |
| +2 Lively | In addition to +1, more big turns, a few wrist-straining diagonals and skewed doubles, more signature moves |
| +3 Very lively | In addition to +2, even more big turns and wrist-straining diagonals, very few top-row downswings and a few side swings (skewed doubles about as often as in human Expert maps) |

- To raise or lower the level for one section, use the “Tech level” section instruction
  ([chapter 5](#5-intent-set-a-policy-for-each-section)). Added to an occurrence of a same-music section, it applies to all
  occurrences of the group.
- Resets (the swing order NLM warns about) are avoided at every level.
- Side swings (cut straight sideways, ← →) and skewed doubles (doubles whose two directions differ by 45° or 135°, such as ↓ with ↘)
  are hard to cut, so they are not used up to +1.
  Side swings in patterns and signature moves are changed to the neighboring diagonal on the same side (for the right hand, ← becomes ↙
  and → becomes ↗). From +2 a few skewed doubles appear, and at +3 a few side swings as well.
- The “Side swings” and “Double angles” section instructions ([“How to place” in chapter 5](#5-intent-set-a-policy-for-each-section))
  take priority over the tech level. Side swings you place by hand in NLM are kept.
- The part of the regeneration report titled 「切りやすさの決まり」 (“easy-to-swing rules”) shows the side swings and skewed doubles in
  the finished map (the report is in Japanese).
- In Create difficulties, each difficulty easier than the base becomes one level simpler per step (you can change this for each row;
  [chapter 8](#8-make-other-difficulties-create-difficulties)).

### Pattern source maps and pattern rarity

The tech level also decides which difficulty of ranked maps the lottery takes patterns from, and how rare the patterns are (the two
rows of “Pattern set” below the table). The “Tech level” section instruction does not change these.

| Level | Pattern source maps | Pattern rarity |
|---|---|---|
| −2 | Hard and Expert | much more standard |
| −1 | Expert and Expert+ | more standard |
| 0 | Expert and Expert+ | normal (quiet parts up to “common” patterns, the most intense part up to “very rare” patterns) |
| +1 | Expert and Expert+ | rarer patterns too |
| +2 | Expert+ only | rarer patterns too |
| +3 | Expert+ only | even rarer patterns too |

- Below the table, the pattern set of the current level is shown like “Patterns of this song: Expert/Expert+ maps.”
- When Create difficulties makes Hard or easier difficulties, patterns from easier maps down to that difficulty are added as well.

### Target density

Set the target amount of notes for the whole song (notes per second). The window shows the notes per second of the current map (and the
number of notes and the ★).

| Choice | What happens |
|---|---|
| Auto | Keep the amount of hit timings found in the song (the default for new songs) |
| Match a ★ band | Match the median notes per second of human maps in the chosen ★ band. Below the band buttons, the notes per second of that band and how many times the current map it is are shown |
| Notes per second directly | Enter the number of notes per second |

- To meet the target, automatic hit timings are added or removed with the same ratio in every bar. The green box below shows how many
  times the current map the target is.
- When adding notes, more hit timings are picked first (weaker sounds on half and quarter beats, from both vocals and drums), and
  **doubles are increased by the same ratio**.
  When reducing, the number of doubles stays the same. To add or remove doubles in one section, use the “Doubles” section instruction.
- If you raise it a lot, parts without enough hit timings to pick up do not reach the target.
- The density line (50–200%) and the section “Density” apply as ratios to the density matched to the target.

### How patterns are chosen

- The pattern of each bar is chosen from the **reference pattern table** (how ranked maps place notes where the melody, other
  instruments and drums move in a similar way). Bars where no similar place is found are chosen by lottery.
- The lottery is seeded by the source audio. The same song always gets the same patterns, however many times you regenerate.
- The lottery is drawn separately for each place. Changing one place does not change all the draws after it.
- In quiet parts of the song the lottery draws standard and common patterns; the more intense the part, the rarer the patterns it can
  draw (the range of rarity is decided by the tech level).
- Normal draws come from the top of the patterns that fit the song's character. **Wildcards** are patterns chosen without checking
  whether they fit the song; they mix in a few surprising swings.
  The wildcard ratio is 10% for every song (3–4 times per song). The main theme (the pattern at the center of the song) never draws a
  wildcard.
- The first map at import, derived difficulties from Create difficulties, alternatives and signature moves are all chosen the same way.

---

## 8. Make other difficulties (Create difficulties)

From the current map (the **base**), make other difficulties (**derived difficulties**). Click “Create difficulties” in the top bar.

![The Create difficulties window](images/tutorial-en/17-expand.png)

| No. | What it shows / what it does |
|---|---|
| ① | Current difficulties (which one is the base, number of notes, ★ and its breakdown Pass, Tech, Acc, whether it is exported, NJS) |
| ② | Which difficulty to put the base in (e.g. put it in Hard, and make Expert and Expert+ above and Normal below) |
| ③ | How many difficulties to make above and below |
| ④ | Difficulties to regenerate (the “All” checkbox / “Only the viewed difficulty”) and the “Default step” for the density |
| ⑤ | Settings for each derived difficulty (density ratio and tech level. Below each row, the pattern set of its level is shown. Also what to do if a map already exists). Open “What changes with each tech level” at the bottom to see the table for each level |
| ⑥ | Create |

- In a derived row you set only the density (the ratio to the base's notes per second) and the tech level.
- By default the density changes by ±10% per difficulty (change it with “Default step”). Lower difficulties are made by thinning out the
  weaker hits of the base; higher difficulties by adding hits. The placement follows the base.
- The default tech level starts from the song's tech level: each difficulty easier than the base is one level simpler per step (down to
  −2), and difficulties equal to or harder than the base use the song's level (the row shows, for example, “Default: −1 Simple”).
  The pattern source maps and pattern rarity are also decided by the row's tech level
  ([chapter 7](#pattern-source-maps-and-pattern-rarity)). Hard and easier difficulties also use patterns from easier maps down to that
  difficulty.
- Opening “What changes with each tech level” shows the same table as the “Density & difficulty” window (under each level heading, the
  difficulties made at that level; the columns of the levels that difficulties use have a light green band).
- Clicking “All” under “Regenerate” while everything is checked unchecks everything. To regenerate only some difficulties, check
  “Regenerate” only in those rows.
- Patterns for derived difficulties are chosen the same way, and derived difficulties also get signature moves.
- Places where the same music repeats in the base (the colored strips in [chapter 4](#4-watch-and-listen-to-the-map)) and repeat sets
  are kept in line in derived difficulties too. Notes are added, thinned out or made into doubles at the same places in every
  occurrence, and the placement follows the model occurrence (mirrored occurrences stay mirrored).
  While you view a derived difficulty, the bottom edge of the “Generated map” track shows the groups kept in line in that difficulty.
- Regenerating the base leaves derived difficulties as they are. A derived difficulty made differently from the base gets an “Old
  method” tag in the “Contents” column of the table in ①. Regenerating it with “Create” brings it in line.
- NJS (note jump speed) and the jump distance (JD) are decided and written for each difficulty (“NJS and jump distance” below).
- When creation finishes, a result table appears at the bottom of the window (for each derived difficulty: notes, notes per second,
  ratio to the base, ★ and its breakdown (Pass, Tech, Acc), parity breaks and NLM warnings).
  While difficulties are being created, the ★ and its breakdown appear for each derived difficulty as soon as it is finished.
  If “Parity breaks” or “NLM warnings” are red, hover over the number to see what and where (the first few places), or click it for a
  list of places below the table.
  “View” in the list closes the window, shows that difficulty and jumps to that place.

| Column | What it counts |
|---|---|
| Pass, Tech, Acc | The breakdown of the ★ (the same as the ★ in the 3D view in [chapter 4](#4-watch-and-listen-to-the-map)). Pass = how hard it is to pass, Tech = how technical the swings are, Acc = how hard it is to get accuracy |
| Parity breaks | The share of swings where the same hand swings up again after an up swing, or down again after a down swing (broken swing alternation) |
| NLM warnings | The number of places where a note of the same hand follows the previous one in almost the same direction (within 45°). The same rule as the swing warning NLM shows when you place notes |

Choose a derived difficulty in “View” in the top bar to switch the timeline, the 3D view and the ★ to that difficulty. Opening a
replay in the lower-left panel also switches to the difficulty of that replay ([chapter 10](#10-watch-your-replays)).

![While viewing a derived difficulty](images/tutorial-en/18-derived-locked.png)

| No. | What it shows |
|---|---|
| ① | View (a derived difficulty is selected) |
| ② | The “Viewing … (derived)” bar (“Create difficulties… (regenerate derived)” and “Go back to the base … to edit”) |
| ③ | The cover over the right panel |
| ④ | The cover over the Instructions list |
| ⑤ | The “Generated map” track (the derived map) |

> **You cannot edit while viewing a derived difficulty.** Add instructions to the base difficulty and regenerate it, and regenerate
> derived difficulties with “Create difficulties”.
> Click “Go back to the base … to edit” to go back.

### NJS and jump distance

- **NJS (note jump speed)** is decided from the ★, the BPM and the difficulty (a formula made from the tendencies of BeatLeader ranked
  maps). It is written every time you regenerate or create difficulties. Values you changed in NLM are not overwritten.
- At the same time, the app writes an offset so that the **jump distance (JD)**, the distance at which notes appear, is a comfortable
  length for each difficulty (a length common in recent ranked maps).
  In Beat Saber, depending on the combination of BPM and NJS, a small change in NJS can make the jump distance double or halve. Setting
  the offset prevents this.
  Offsets you set in NLM are not overwritten.
- When you view the map with a different NJS in the 3D view, the JD stays at the comfortable length for that difficulty, as long as
  the difficulty uses the offset decided by the app. If you type a number in the JD field, that JD is kept.

**Set the speed in the 3D view**

You can also play the map in the 3D view to check the speed, and use a comfortable NJS for the map.

![NJS in the 3D view settings and “Use for the map”](images/tutorial-en/18b-njs.png)

1. While viewing the base difficulty, change “NJS” (①) in the 3D view settings to find a comfortable speed.
2. Turn on “Use for the map” (②) under NJS. That value becomes the NJS of the base difficulty and is written to the map (.nlmf) right
   away (it stays the same when you regenerate).
   A line like “✓ NJS of the base (Expert+) (set in 3D)” appears below (③).
3. Derived difficulties you make with “Create difficulties” from now on get an NJS shifted from the value you set, by the same steps
   as the formula. Derived difficulties that already exist do not change; to match them, create them again or change them in NLM.

- Turn off “Use for the map” to go back to the formula value.
- If you later change the base NJS in NLM, the NLM value is used (the 3D view shows in orange “Using … edited in NLM as the base”).
  If you then change the value in the 3D view or turn on “Use for the map” again, the 3D value is used (whichever you set last wins).
- “Use for the map” cannot be turned on while you view a derived difficulty, a history version or an alternative, or while the map is
  being regenerated.

### Section check

Open “Compare” on the timeline to see the “Section check” track. For each section it shows how close it is to human maps and how alike
sections are to each other. Use it as a guide to which sections to regenerate.

![Section check](images/tutorial-en/19-section-check.png)

| No. | What it shows |
|---|---|
| ① | The “Section check” track (for each section: the share of sequences also found in human maps, added instructions, signature moves) |
| ② | The tooltip shown when you hover over a section |
| ③ | Signature move places on the “Generated map” track |
| ④ | The section selected by clicking the check track |

---

## 9. Export to Beat Saber

Click “Export to Beat Saber” in the top bar. You can export without NLM.

![The Export to Beat Saber window](images/tutorial-en/20-bs-export.png)

| No. | Item | What it does |
|---|---|---|
| ① | Song info | Song name, Subtitle, Artist. What you enter is also written to the .nlmf, so NLM shows the same |
| ② | Mapper | The name of the map's author (**required**). It is filled in for the next song too |
| ③ | Preview | The part played on the song select screen |
| ④ | Cover image | The current cover and other candidates (covers used before, images in the audio folder). You can also change it with “Other image…” or by pasting. The one you choose goes into the .nlmf right away (NLM shows the same). You can export without a cover |
| ⑤ | Difficulties to export | Check the difficulties to export |
| ⑥ | Beat Saber song folder | The export destination (CustomLevels). The app looks for the BSManager, Steam and Oculus locations and lists them. You can also choose a folder with “Choose another folder…” |
| ⑦ | Folder name | The name of the folder to export to. Only letters, digits, spaces and `- _ . ( ) [ ] & ' ! + ,` can be used (the same rule as NLM). The export location is shown below it |
| ⑧ | Playlist | Turn on “Add to a playlist” to add the song to a playlist. The default is “Auto Note Plotter”. You can also choose an existing playlist or a new one |
| ⑨ | Export | Cannot be pressed while something is missing |
| ⑩ | Missing items | The reasons why “Export” cannot be pressed |

- At first, the difficulties that have the export mark are checked (the app puts the mark on difficulties it makes; you can remove it
  in NLM's export settings).
  Difficulties without the mark can be exported too if you check them.
- If you export derived difficulties made differently from the base ([chapter 8](#8-make-other-difficulties-create-difficulties))
  together with it, a note appears. To bring them in line, regenerate them with “Create difficulties” before exporting (you can also
  export as is).
- When you choose a different song folder, the list of playlists is reloaded from the same Beat Saber as that folder.
- The export location is shown below the folder name. If it is the folder you last exported this song to, it says “(the folder you last
  exported to on …; it will be overwritten)”.
- If another folder with the same name already exists at the destination, it says *A folder with the same name already exists
  (contains “song name”, author). If it is another map, it will be overwritten.* (If that map was exported with this app, “a map
  exported by this app” is added inside the brackets.) Change the folder name so that you do not overwrite another map.

![When a folder with the same name exists (the destination part)](images/tutorial-en/20c-bs-exists.png)

| No. | What it shows |
|---|---|
| ① | Folder name (here, the folder name of “Demo Song 2”, which was already exported, has been entered) |
| ② | The notice that a folder with the same name exists (the song name and author inside, and whether it is a map exported by this app) |

### Song volume

“Song volume”, below the difficulties to export, can raise quiet songs to a comfortable level (whether it is on is remembered for the
next export).

![Song volume](images/tutorial-en/20b-bs-loudness.png)

| No. | Choice | What it does |
|---|---|---|
| ① | Normalize the song volume automatically | Raises quiet songs to the average loudness (−9 LUFS, typical for custom songs). It stops before the sound clips and does not lower loud songs. It is the same value as NLM's “Auto”, and it is also written to the volume correction in the .nlmf |
| ② | Tame the loudest moments a little to raise it further (limiter) | Songs that cannot be raised because their loudest moments have no headroom are raised to −9 LUFS by slightly limiting just those moments (at most 8 dB, only songs quieter than −11 LUFS). The sound changes slightly. This is only in the song.egg exported by this app, not when you export from NLM. It takes 10–20 seconds. Available when ① is on |

Click “Export” to write Info.dat, the map of each difficulty, song.egg (the audio) and the cover image.

![After exporting](images/tutorial-en/21-bs-exported.png)

| No. | What it shows |
|---|---|
| ① | Log (song info also written to the .nlmf, song.egg, exported files) |
| ② | The exported folder and the playlist the song was added to |
| ③ | Export again (changing the settings or the cover turns it back into “Export”) |

- If you export the same song again with the same folder name, it overwrites the same folder and replaces the earlier entry in the
  playlist (the same song does not appear twice).
- Every export also saves a copy of the exported map in the work folder. Even if you regenerate and export again later, replays are
  shown with the map as you played it ([chapter 10](#10-watch-your-replays)).
- If Beat Saber is running, reload the song list (SongCore's Refresh, or restart the game) to see the song.
- If the export fails, the window shows the reason. If it says “Export this map from NLM”, open the map in NLM and export it from NLM
  (the map uses NLM features this app does not copy, such as NLM's cover image correction).

### Uploading to BeatSaver

The Info.dat of an exported map carries a mark showing it was made with this app (`Auto Note Plotter` and the version in
`_customData._editors`).

- When you upload to BeatSaver, declare it according to BeatSaver's rules ([Content Policy](https://beatsaver.com/policy/tos)). For
  maps made with this app, choose “BeatSage or another AI mapping tool was used to create this map” on the upload page (the other
  choice is “I made this map myself with no AI assistance”).
- BeatSaver may delete automatically made maps after 90 days (Content Policy).

---

## 10. Watch your replays

You can watch your Beat Saber replays (BeatLeader recordings) inside the app, at the same playback position as the generated map.
Find the places where you struggled or where the notes felt too sparse, then select that section right there and add intent.

To show replays, the app includes BeatLeader's (BL's) web replay viewer (BeatSaber-Web-Replays, MIT license). This tutorial calls it
the “BL replay app”.
You can watch replays even for maps you have not uploaded to BeatSaver, because the app provides the map as you played it.

### Before you start

- When you play Beat Saber with the BeatLeader mod, replays (.bsor) are saved in `UserData\BeatLeader\Replays` in the Beat Saber
  folder.
- The app finds the replay location automatically from the BSManager, Steam and Oculus Beat Saber locations, the same way as for the
  export destination.
  If it cannot find it, enter the location in “Replay location” at the bottom of the “Replays” window (from the top bar) and click “Use
  this location” (“Back to automatic” returns to the automatic location).
- Export songs made with the app with “Export to Beat Saber” ([chapter 9](#9-export-to-beat-saber)) before playing them.

### The list of replays

Click “Replays” in the top bar to open the Replays window. At the top of the window, switch between “This song” and “All history”.

![The Replays window (This song)](images/tutorial-en/24-replays-song.png)

| No. | What it shows / what it does |
|---|---|
| ① | Switch between “This song” and “All history” (table below) |
| ② | The list of replays (columns in the table below) |
| ③ | View here (opens it in the lower-left panel, in sync with the app) |
| ④ | View in BL replay (opens it in another browser tab) |
| ⑤ | Replay location (enter the location here if it is not found) |

| Tab | What it shows |
|---|---|
| This song | Replays of the song open now (newest first) |
| All history | Replays of every song, newest first (songs made with the app and other people's maps). Each has the cover image, song name and author, and songs made with the app have an “ANP” mark. Narrow them down with “Search by song or author” and “Songs made with ANP only”. They appear 100 at a time; “Show more” shows the rest. For songs made with the app, “Open song” opens that song |

![The Replays window (All history)](images/tutorial-en/25-replays-all.png)

| No. | What it shows / what it does |
|---|---|
| ① | Search by song or author |
| ② | Songs made with ANP only |
| ③ | Song (cover image, song name, author. Songs made with the app have the “ANP” mark) |
| ④ | “Quit” and “Failed” tags (plays you quit partway, or failed partway) |
| ⑤ | Open song (opens a song made with the app that is not open now) |

| Column | What it shows |
|---|---|
| Played at | The date and time you played |
| Difficulty | The difficulty you played (for characteristics other than Standard, that name too) |
| ★ | The ★ estimate of the map as you played it (an approximation of BeatLeader's ★, without modifiers). It is measured from the visible rows down, so it takes a moment to appear. — means it could not be measured, for example because the map as played is not on this PC |
| Accuracy | An estimate of score ÷ maximum score (the modifier multiplier is included) |
| Misses | The number of misses, bad cuts, bombs and walls |
| Modifiers | The modifiers used (abbreviations; hover for the full name), and the “Failed” (failed partway) and “Quit” (returned to the menu from pause, or restarted) tags |
| Map | The map used to open the replay. “Map as played” (the copy saved when exporting, or the same map in Beat Saber's song folder), “Rebuilt from the replay” (when there is no copy of the map as played, it is rebuilt from the notes recorded in the replay; walls, arcs and chains are not shown), “No map” (a song you have not exported yet; it cannot be opened), “BeatSaver map” (someone else's map) |

| Button | What it does |
|---|---|
| View here | Opens a replay of a song made with the app in the lower-left panel, keeping the playback position in sync with the app's tracks and 3D view (“Watch in the lower-left panel” below). For a replay of another song, it opens that song first |
| View in BL replay | Opens it large in another browser tab (when you use the app window, it opens in your usual browser). It does not sync with the app |

- Replays of other people's maps (BeatSaver maps) are opened with the same map in your Beat Saber song folder (CustomLevels), or, if it
  is not there, by downloading the version you played from BeatSaver
  (this needs the internet; versions deleted from BeatSaver cannot be opened). Cover images in All history are also loaded from
  BeatSaver if they are not on your PC (loaded ones are saved in the work folder).
- All history takes a few seconds the first time you open it.
- The player name and icon are loaded from BeatLeader by the BL replay app (if you are offline, they are simply not shown).

### Watch in the lower-left panel

Switch the header of the “Instructions” panel at the lower left to “Replays” to open the BL replay app inside the panel (“View here”
in the Replays window opens it too).
At first, it opens the replay you opened last time, or the newest replay of this song. The panel becomes wider for replays (drag the
border to change it).

![Watching a replay in sync in the lower-left panel](images/tutorial-en/26-replay-pane.png)

| No. | Panel item | What it does |
|---|---|---|
| ① | “Replays” in the header | Switches with “Instructions” |
| ② | Replay selector | Choose from this song's replays (played at, difficulty, accuracy, misses) |
| ③ | Sync | When on, the replay and the app keep the same playback position (on at first; the text turns green while connected) |
| ④ | ↻ | Reloads the list (e.g. right after playing). If the opened replay has not loaded, it opens it again |
| ⑤ | New tab | Opens this replay large in another browser tab (not synced) |
| ⑥ | BL replay app | The replay plays here. Use the bar at the bottom to play, stop and move the time (while synced, the app's tracks and 3D view follow) |
| ⑦ | View | Changes to the difficulty of the opened replay (“Difficulty” below) |

**While synced**

- When you play, stop or move the time bar of the replay, the app's tracks, 3D view and time follow.
- When you move the position in the app (clicking a track, ← →, Home, ▶ in the Instructions list and so on), the replay moves too.
- The app's ▶ and Space play and stop the replay. Playing a selected section stops the replay at the end of the section.
- The sound is the replay's sound (with hit sounds). The app's separated stems and the 3D view's hit sounds are silent.
- Turn off “Sync” to let the replay and the app move separately. Switching the panel back to “Instructions” stops the replay and
  returns to the app's sound.

Stop the replay where you missed, drag over that bar on the tracks to select it, and you can add instructions in the right panel while
staying in sync.

**Difficulty**

Every time you open a replay, “View” in the top bar changes to that replay's difficulty (the “Generated map” track, the 3D view and the
★ switch to that difficulty).
If it is a derived difficulty, you cannot edit while viewing it ([chapter 8](#8-make-other-difficulties-create-difficulties)). Go back
to the base difficulty before adding instructions.
If the song has no map for that difficulty, or you are viewing a history version or an alternative, “View” stays as it is (the panel
shows a message).

**Plays you quit partway**

Plays you quit partway (returned to the menu from pause, or restarted) get a gray “Quit” tag in the list.
In the lower-left panel, playback stops where the recording ends (where you quit). When you open such a replay, a message like “Play
quit partway: until 0:03.9 (…)” appears.
Plays that ended because you failed also stop at the end of the recording.

**Differences from the app's 3D view**

- The replay plays with the view you had in the game (the JD set in the game), while the app's 3D view uses the map's NJS and JD. The
  distance at which notes appear may differ, but the cut times are the same.
- If you changed the lead-in or the song position in NLM after playing, the replay and the app are off by that amount.

> If the BL replay app has not loaded after 25 seconds, the panel shows a message. Reopen it with ↻.

---

## 11. Finish in NLM

The generated map is an NLM project file (.nlmf), so you can open it in NLM to touch it up and add lighting.
When you set the NLM location in the setup window, “Open in NLM” in the top bar becomes available.

What you change in NLM is **not lost** when you regenerate in the app.

| What you do in NLM | When you regenerate |
|---|---|
| Change the contents of a generated clip (move, add or delete notes) | The clip is kept (the app recognizes it as edited) |
| Put `#keep` in the name of a clip you did not change but like | The clip is kept |
| Delete the clips in places you do not want notes | That place stays empty (no notes are placed) |
| Make your own clips | They are kept |
| Lighting | Not touched |

If the map was saved again in NLM since the last regeneration, the app makes a backup (in `out\old\` in the work folder) before
overwriting it.
On the app's “Generated map” track, clips edited in NLM are colored. To protect a whole section, you can also use the “Keep as is”
instruction.

### What to write in names

Writing certain tags in NLM clip and marker names changes what happens when you regenerate. Use the ASCII tags below. The Japanese
words (shown for reference) work the same way, on a screen in any language.

| Where to write | Tag | Japanese word (same effect) | What happens |
|---|---|---|---|
| Clip name | `#keep` | 「固定」 | The clip is kept when you regenerate |
| Marker name | `#fromhere` | 「ここから」 | Everything before this marker's beat stays as in the current map; only what comes after it is regenerated |
| Marker name | `#drums` | 「ドラム」 | From this marker to the next marker, notes follow the drums and instruments instead of the vocals |
| Marker name | `#vocals` | 「歌」 | Ends the `#drums` range here and goes back to the vocals |
| Start of a marker name | `//` | 「※」 | A comment for people (it does not split sections; comments are listed in the regeneration report) |

- You can put a tag anywhere in the name, as a separate word, for example `Chorus #drums`. A tag is not recognized when letters or
  digits run right into it (such as `#drumroll`). Upper and lower case do not matter.
- On a screen in any language other than Japanese, the names of clips the app makes start with `Auto` (「自動」 on the Japanese
  screen), and “Keep section” in the Alternatives window adds `#keep`.
- The full list of aliases and the detailed rules are in
  [section 8 of Making a language pack](language-packs.en.md#8-name-aliases-for-people-who-cannot-type-japanese).

---

## 12. Settings, moving the work folder, updates

### Setup

Click “Setup” in the top bar to open the setup window at any time. There you can change the NLM location, reinstall the stem separation
component, change the screen language and more.

### Screen language

Choose the screen language in “6. Language” at the bottom of the setup window.

![The language section](images/tutorial-en/22b-setup-language.png)

| No. | What it shows / what it does |
|---|---|
| ① | Screen language (“Automatic (Windows display language: …)”, 日本語, English, 简体中文, 繁體中文, and installed languages). The screen reloads when you choose |
| ② | Current language |
| ③ | List of languages (Language, File, Translated / all, Author, Location) |
| ④ | Install language pack… |
| ⑤ | Open pack folder |
| ⑥ | Export template |

- “Automatic” follows the Windows display language (Japanese if Windows is in Japanese, English otherwise). The app includes Japanese,
  English and Chinese (Simplified and Traditional).
- For other languages, install a language pack made by a translator (a single JSON file, e.g. `ko.json`) with ④, and you can choose
  it. After installing, the app asks whether to switch to that language.
- Untranslated texts are shown in English. The “Translated / all” column of the list shows how much is translated.
- How to make and share a language pack (including how to use the template from ⑥) is described in
  [Making a language pack](language-packs.en.md).
- The regeneration report and the log shown while regenerating stay in Japanese, whatever the screen language.

### Move the work folder

To move the work folder to another place (such as another drive), click “Move work folder…” in the setup window.

![Moving the work folder](images/tutorial-en/22-setup-move.png)

| No. | What it shows / what it does |
|---|---|
| ① | Destination (an empty folder or a name that does not exist yet) |
| ② | Estimate (amount to move, current location, free space at the destination, estimated time, notes) |
| ③ | Move |
| ④ | Cancel |

- Within the same drive, it finishes at once. To another drive, everything is copied and checked before the original is deleted (if it
  stops partway, the original is kept).
- Locations written inside the generated maps (audio, cover image) are also updated to the new place.
- If a song from this app is open in NLM, close NLM first.

You can move the app itself (the extracted folder) to another place as a whole (the settings and the work folder are outside the app).

### Updating the app

If a new version is available when the app starts, a notice appears at the top right and the version button is colored.

![Notice of a new version](images/tutorial-en/23b-update-notice.png)

| No. | What it shows |
|---|---|
| ① | Version button (current version → new version) |
| ② | The “New version … is available” notice (“Later”, “See changes / update”) |

Click the version button to open the update window.

![The update window](images/tutorial-en/23-update.png)

| No. | What it shows / what it does |
|---|---|
| ① | Changes (for the versions newer than yours) |
| ② | Download size, free space needed on the app's drive (including extraction), what is kept |
| ③ | Skip this version, Later, Update |

- “Update” downloads and checks the new version, replaces the app and restarts it. The work folder, settings and stem separation
  component stay as they are.
- The window shows the download size and the free space needed on the app's drive (including extraction). Check that there is enough
  free space before clicking.
- Turn off “Check for a new version at startup” at the bottom left of the window to stop checking when the app starts.
- One previous version is kept in `_previous_<version>` in the app folder.
- When there is an update you should install soon, or a version that must not be used is found, a notice appears every time the app
  starts and the version button gets a ⚠ (“Skip this version” is not shown). Please update soon.

### The first regeneration after updating

v2.0.0 changed how maps are made (reference pattern table, doubles on drums, repeat sets, avoiding hard-to-swing placements by
default, and more).
Songs made with v1.x show “The generation method has been updated” at the next regeneration, and **the whole song is regenerated even if
you choose “Regenerate changed parts only”** ([chapter 6](#regenerate)).

- The map from before the regeneration stays in “History”, so you can always go back.
- Clips edited in NLM and clips with `#keep` (or 「固定」) in their name are kept. For parts you want to keep as they are, put `#keep` in
  the clip name in NLM before regenerating ([chapter 11](#11-finish-in-nlm)). For a whole section, you can also use the “Keep as is”
  instruction.
- The first “changed parts only” regeneration right after regenerating all may move notes a little even where you did not change
  instructions (from the second time on, they do not move).
- In songs with a “#fromhere” marker, only the part after the marker gets the current method. To bring the whole song to the current
  method, remove the “#fromhere” marker and regenerate all.
- Derived difficulties stay with the old method when you only regenerate the base. Regenerating them with “Create difficulties” brings
  them in line ([chapter 8](#8-make-other-difficulties-create-difficulties)).
- The “Library” window is now “Density & difficulty” ([chapter 7](#7-change-the-density-and-difficulty)). Earlier settings become as
  follows.
  - The target density is kept as it is.
  - Songs whose “placement difficulty” was “up to easy” get tech level −1; “up to normal” and “up to hard” get 0.
  - Year, difficulty, pattern frequency and ★ band are dropped (the pattern source maps and pattern rarity are decided by the tech
    level).
  - The wildcard ratio field is gone, and the ratio is now 10% for everyone.
- “Up to easy” in a Create difficulties row sets that row's tech level one step below the default. The row's ★ band, pattern range and
  pattern frequency are removed and return to the default.
- 「1段やさしく」 (one band easier) and 「1段難しく」 (one band harder) of the ★ band section instruction are converted to “−1 simpler” and
  “+1 livelier” of the tech level.
- The section instructions “Pattern range” and “Pattern variety”, the raising side of “Arm height”, and the ★ band chosen by ★ range no
  longer have any effect. They are shown with the “Removed instructions (no effect now)” tag
  ([chapter 5](#tags-when-an-instruction-did-not-work)).
- “Widen to very rare patterns” and the ★ band choice for alternatives are gone, and 「★」 and 「静」 (quiet) in marker names no longer
  have any effect.
- Other section instructions, same swings and the density line can be used as they are.
- Where you wrote 「ドラム」 or 「歌」 in a marker name as part of another word (e.g. 「ドラムソロ」), it no longer works as a mark. To
  make it a mark, write it as a separate word (e.g. 「サビ ドラム」), or use `#drums` (e.g. `Chorus #drums`;
  [“What to write in names” in chapter 11](#what-to-write-in-names)).
- On a PC whose Windows display language is not Japanese, the screen becomes English after updating (v1.x was in Japanese only). To use
  Japanese, choose 「日本語」 in “Screen language” above.

### Updating the stem separation component

For each app version, there is a combination of stem separation component versions that has been tested.

- When “Setup” in the top bar gets a small mark and the setup window says “Not in the recommended state”, some components have versions
  different from the tested combination.
  You can keep using it as is. Click “Update (download about …)” to download again only the components that differ (“Later”
  postpones it).
- When a component version is too old or must not be used, the setup window opens, and you cannot import new songs until the update is
  done.
- When it says “An app update is needed”, reinstalling the component does not help. Update the app to a new version from “Check for app
  updates”.

---

## 13. Troubleshooting

**The installation of the stem separation component stopped partway**
Open the app again and the setup window appears. Click “Resume installation” to continue from what is already downloaded.

**It says “Not enough free space”**
Choose a drive with enough free space as the install location (the GPU version uses up to about 8 GB while installing).

**Separating songs is slow**
The CPU version takes longer than the GPU version (about 5 minutes for a 4-minute song). If you have an NVIDIA graphics card but the CPU
version is recommended, update your graphics card driver, then choose the GPU version with “Reinstall…” in the setup window.

**At startup, the screen stopped with only the top bar**
Right after Windows starts, a temporary problem can keep the app from loading parts of the screen. The app notices this and reloads. If
that does not fix it, close the app and open it again.

**Audio such as m4a cannot be read or exported**
m4a, aac and wma need ffmpeg. Install ffmpeg with `winget install Gyan.FFmpeg` and restart the app, or convert the audio to flac, wav,
mp3, ogg or similar before importing.

**After updating, the map changed when I regenerated, even though I did not change any instructions**
This is because v2.0.0 changed how maps are made. Songs made with the old method are regenerated entirely with the current method even
if you choose “changed parts only”. You can go back to the earlier map from “History”
([“The first regeneration after updating” in chapter 12](#the-first-regeneration-after-updating)).

**The “Library” button and the year and pattern frequency fields are gone**
In v2.0.0, the “Library” window became “Density & difficulty”, where you set only the target density and the tech level. The pattern
source maps and pattern rarity are decided by the tech level ([chapter 7](#7-change-the-density-and-difficulty)).
To change the ★ (difficulty), use the target density, the density line, the section “Density” and Create difficulties.

**I chose “Regenerate changed parts only”, but the whole song changed**
After you change song-wide settings such as “Density & difficulty”, after the generation method has been updated, or when the previous
version is unknown (for example, there is no history), the app cannot follow the previous map, so everything changes.
The reason is shown at the top of the window that asks how to regenerate ([chapter 6](#regenerate)).

**It says “The reference pattern table cannot be used”**
The reference pattern table is included with the app. If it is missing or its version does not match, maps cannot be made, so reinstall
the app (the work folder and settings can be used as they are).

**The screen is in Japanese / I want to switch to English**
The first language follows the Windows display language, so on a Japanese Windows the app starts in Japanese. Click the second button
from the right end of the top bar, 「準備と設定」 (Setup), just left of 「終わる」 (Quit). In its last section, 「6. 言語（Language）」,
choose “English” in 「画面の言語」 (Screen language). The screen reloads in English ([“Screen language” in chapter 12](#screen-language)).

**The Beat Saber song folder cannot be found**
Choose the `CustomLevels` folder with “Choose another folder…” in the export window
(for the Steam version, `Beat Saber\Beat Saber_Data\CustomLevels`; for BSManager, `SharedContent\SharedMaps\CustomLevels`).

**The exported song does not appear in the game**
If Beat Saber is running, reload the song list. If it still does not appear, check that the export destination is the `CustomLevels` of
the Beat Saber you are playing.

**BeatSaver rejects the upload with “Must be present”**
Maps exported with v1.0.0 were missing fields that BeatSaver requires in the difficulty files (they can be played in the game). Export
them again with v1.1.0 or later before uploading.

**Replays do not appear in the list**
Replays are saved only when you play Beat Saber with the BeatLeader mod. If it says “Replay location not found”, enter
`<Beat Saber folder>\UserData\BeatLeader\Replays` (with BSManager,
`<BSManager folder>\BSInstances\<version (e.g. 1.40.8)>\UserData\BeatLeader\Replays`) in “Replay location” in the Replays window and
click “Use this location”. If a replay you just played does not appear, reopen the Replays window, or reload with ↻ in the lower-left
panel.
If it does not appear in “This song”, check that you exported that song to Beat Saber before playing (“All history” shows replays of
every song).

**A replay cannot be opened**
If the “Map” column says “No map”, the map as played cannot be found. BeatSaver maps need the internet, because the map is downloaded
from BeatSaver (versions deleted from BeatSaver cannot be opened).

**“Open in NLM” cannot be pressed**
Choose the location of NLM (`NonLinearMapper.exe`) in the setup window.

**Section names or borders are wrong**
Open the map in NLM, fix the markers (sections), save, and regenerate in the app.

---

That covers the whole flow, from importing a song and deciding a policy to playing it in Beat Saber. After you play, find the places
that bothered you in the replay, add intent and regenerate, as many times as you like.
