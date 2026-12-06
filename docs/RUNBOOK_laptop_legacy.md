# SOCK DROP: how to make and upload the next episode

This folder holds everything a fresh Claude session needs to make the next SOCK DROP episode the same way Episode 1 was made.
Laptop folder: `C:\Users\Justi\Videos\SOCK DROP\pipeline` (Windows). The finished videos go in `C:\Users\Justi\Videos\SOCK DROP\`.

## 0. Read the state
- `series_state.json`: characters, format rules, episodes made, the planned beats, and the season arc. Episode number N = `last_episode_made + 1`. Season = ceil(N / season_length) (20 episodes per season).
- If the previous episode's `status` says its upload is still pending, finish that upload first (step 6), then make episode N.
- Series bible doc (Claude Docs): https://claude.ai/artifact/Fv8YdwjrkaoqnMTFcnR44m

## 1. Set up the cloud workspace
- Stage every file in this folder into the cloud workspace with device_stage_files and copy them into a working directory such as `/home/claude/epN`.
- `pip install --break-system-packages pycairo "sherpa-onnx==1.10.46" soundfile scipy` (sherpa-onnx must be 1.10.46: newer versions break the kokoro-en-v0_19 voices).
- Voice model: `curl -L -o kokoro.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-en-v0_19.tar.bz2 && tar xjf kokoro.tar.bz2` into `/home/claude/tts/` (voices.py expects `/home/claude/tts/kokoro-en-v0_19`).
- Fonts used: "Archivo Black" (titles, timer) and "Poppins" bold (captions). Both are preinstalled in the workspace.

## 2. Write the episode
- Use the planned beat for episode N if there is one. Otherwise write a new one that follows `season_1_arc_after_6` (or the current season's arc) and the format rules. Every 20th episode is a season finale: give it a bigger payoff, and write the next season's arc into the state file.
- Length 45-60 s. Keep the loop: the final line cuts off into the opening "NOT THE SPIN CYCLE!".
- Family-friendly, original, no real brands, characters or songs.

## 3. Build it (reuse the Episode 1 code)
- `art.py` has the characters (sock() for Pip and Penny, remy(), grizzle(), hand(), text helpers). Reuse it as is, and add new prop or character functions to it for the episode's new lost object.
- `scenes.py` is Episode 1's scene file. Keep it as a reference copy (`scenes_ep1.py`), then write a new `scenes.py` for episode N with the same interface: `SCENES` list, `VO` start times, `frame(ctx, t)`, `TOTAL`. Reuse backgrounds such as lint_lands(), dryer_front() and portal().
- `voices.py`: replace `LINES` with episode N's lines (segments plus gaps), run it, then set the `VO` start times in scenes.py from `vo/durations.json`.
- `audio.py`: keep the synth helpers and theme(); rewrite the SFX and music cue section for the new timeline. Keep the shared dryer-rumble loop seam at the end and start.
- `captions.py`: rewrite the caption list for the new lines (it writes captions.srt, captions.ass and captions.json).
- Check before the full render: `python3 contact.py sheet.png <times...>` draws frames into a contact sheet. Look at the busiest moments and fix any overlaps, off-screen characters or wrong arm directions (face=-1 flips the local x of the arms).
- Render: `python3 render.py`, then concat the clips (concat demuxer, -c copy), mix the audio (`audio.py`), loudnorm to -14 LUFS, and mux. Produce `SockDrop_EpN_clean.mp4` and `SockDrop_EpN_captions.srt`.
- Check frames of the finished file at about 10 moments before going on.

## 4. Save to the laptop
Commit to `C:\Users\Justi\Videos\SOCK DROP\`: `SockDrop_EpN_clean.mp4` and `SockDrop_EpN_captions.srt`. Also commit the updated pipeline files (art.py, the new scenes as `scenes_epN.py`) back into `pipeline\`.

## 5. Finish in CapCut (computer use; apps: CapCut plus its versioned capcut.exe)
1. If CapCut opens inside an existing project, use Menu > Back to home page. Never edit the user's other projects.
2. Click Create project, then Import > From device and type the full path of `SockDrop_EpN_clean.mp4`. Drag the clip onto the timeline at 0.
3. Text > Local captions > Import file > `SockDrop_EpN_captions.srt`, then click the + on its thumbnail to add it at the playhead (0:00).
4. Select a caption clip with "Apply to all main captions" on. Set the font size to 16 (type it in the field, then click the field and press Return), turn on Bold, and pick the preset style "white text, black outline" (4th swatch). Set Transform Position Y to -950 (type it, then click the field and press Return; Tab and Escape steal focus).
5. Export: name `SockDrop_EpN_FINAL`. It saves to `C:\Users\Justi\Videos\`, 1080p, 30 fps, H.264.
6. Stage the export back and check its frames and loudness.

## 6. Upload, fill in every detail to match the episode, and publish (Justin asked for this to be fully automatic)
Write fresh details for THIS episode from its script. Never reuse the previous episode's text.
- **Title:** under 60 characters and curiosity-driven, about this episode's hook (Ep 1 example: "Where Do Your Missing Socks Actually Go? 🧦"). One emoji at most.
- **Description:** 2-3 short lines teasing this episode's story without spoiling the twist, then "SOCK DROP, Episode N: <episode title>. An original animated series with a new episode every two days. Follow so you don't lose Pip!", then the hashtags `#shorts #animation #cartoon #missingsocks #animatedseries #funnyshorts #familyfriendly #sockdrop`, plus one or two hashtags for the episode's new character.
- **Tags:** the base tags in `youtube.tags`, plus 2-4 tags for this episode (the new character, the setting).
- **Settings, every time (from `youtube` in series_state.json):** made for kids = YES; category Film & Animation; language English (United States); AI-use disclosure = "Yes, AI was used"; paid promotion = No. Captions are burned in, so skip Subtitles.
- **Visibility:** Schedule as public on the next midnight, 12:00 AM, time zone (GMT-0500) Local Time (Eastern). If midnight has already passed or is under 30 minutes away, schedule for the following midnight.

Getting the file onto YouTube (try in this order):
A. **CapCut:** in the export dialog, open the YouTube tab, set Private, and upload. Then open the video in YouTube Studio and set every detail above, then Schedule.
B. **Claude in Chrome** (mcp__claude-in-chrome__* tools, Justin's Chrome, already signed in to YouTube Studio as StreetFamee): its file_upload accepts files in /home/claude up to 3.8 MB. Make a small upload copy with 2-pass x264: video about 450k, `-preset slow`, AAC 48k. That's about 3.4 MB for 50 s; check it is under 3.6 MB. Then go to studio.youtube.com, Create > Upload videos, find the hidden file input with find/read_page, file_upload it, and fill in the details above (title box: click, ctrl+a, type; the description box can keep a stray "a" after ctrl+a, so press ctrl+Home then Delete to check). Then Next x3 > Schedule.
C. If neither works (CapCut not linked and Chrome not reachable), keep the finished file, set status "exported; upload pending", and message Justin with the exact file path, title, description and tags, so he can pick the file and you or he can finish.
- After scheduling, read the "Video scheduled" dialog and record the Shorts URL and publish time.

## 7. Record it
- Update `series_state.json`: last_episode_made, the episode entry (title, youtube_title, summary, status, scheduled time), remove it from `planned`, and add a one-line `log` entry. Commit it back to the laptop.
- Add the episode to the series bible doc in a short "Episode log" section (episode, title, publish date, one-line summary).
