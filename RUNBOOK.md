# SOCK DROP: making and publishing an episode in the cloud

Justin asked for this to run fully automatically: every two days, a fresh cloud session makes the next episode, writes YouTube details that match it, and publishes it. There's no laptop, CapCut or browser in this process.

- Repo: `justin099022-bot/sock-drop` (public). The code is in `pipeline/` and the progress file is `series_state.json`.
- Series bible doc (Claude Docs): https://claude.ai/artifact/Fv8YdwjrkaoqnMTFcnR44m
- YouTube channel: StreetFamee, uploaded through the **Zapier** connector (app `YouTubeV4CLIAPI`, action `upload_video`, tool_name `youtube_upload_video`, connection "YouTube #3" = `02da7d69-11a2-8ed7-bbbe-37d095da8c60`, the only one to use).

## 0. Get the repo and read the state
1. Run `add_repo` (owner `justin099022-bot`, repo `sock-drop`, access `push`), then clone it to `/home/claude/sock-drop` the way the tool says.
2. Read `series_state.json`. Episode N = `last_episode_made + 1`; season = ceil(N / 20). If the previous episode's status says its upload is pending, publish that one first (step 5) using its release asset.

## 1. Set up
- `pip install --break-system-packages pycairo "sherpa-onnx==1.10.46" soundfile scipy` (it has to be sherpa-onnx 1.10.46).
- Voice model: `mkdir -p /home/claude/tts && cd /home/claude/tts && curl -L -o kokoro.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-en-v0_19.tar.bz2 && tar xjf kokoro.tar.bz2`
- Work directory: `cp -r /home/claude/sock-drop/pipeline /home/claude/work && cd /home/claude/work`. Fonts used: Archivo Black and Poppins (both preinstalled).

## 2. Write the episode
- Use the planned beat for N if there is one. Otherwise write a new one that follows `season_1_arc_after_6` (or the current season's arc) and the `format_rules`. Episode 20 of each season is a finale: write the next season's arc into the state file.
- 25-35 seconds (aim for about 30). Condense the planned beats: fewer beats, faster cuts, keep only what drives to the payoff. Viewers in the Shorts feed decide in the first 2 seconds (Ep1 at 49 s kept ~22%; the channel's best Short kept ~51%).
- Cold open: frame 1 is the episode's most exciting or funniest moment (or the cliffhanger payoff), already in motion. No title card, logo, recap or slow establishing shot first; move any intro to the end or drop it.
- The first spoken line is 8 words or fewer and makes kids want to know what happens. Something visibly happens every 1-2 seconds.
- End on a quick gentle cliffhanger; any "follow" CTA lasts 2 seconds or less. The last shot flows back into the first shot so it loops. The YouTube title says the exciting thing in plain words a kid understands.
- Original and family-friendly, made for kids.

## 3. Build it
- `art.py` holds the characters (sock(), remy(), grizzle(), hand(), text helpers). Add new prop or character functions for the episode's new lost object.
- Save Episode 1's `scenes.py` as `scenes_ep1.py` for reference. Write a new `scenes.py` with the same interface (`SCENES`, `VO`, `TOTAL`, `frame(ctx, t)`) and reuse its backgrounds (lint_lands, dryer_front, portal, ...).
- `voices.py`: replace `LINES`, run it, then set the VO start times from `vo/durations.json`.
- `audio.py`: keep the synth helpers and theme(); rewrite the cue section for the new timeline. Keep the dryer-rumble loop seam.
- `captions.py`: new caption list (writes captions.ass/.srt/.json). The ASS style is already right: Poppins 96, white with a black outline, MarginV 440.
- Check before rendering: `python3 contact.py sheet.png <times>`, then look at it with Read and fix overlaps and off-screen elements (face=-1 flips the arm x values).
- Render: `python3 render.py` → concat with `-c copy` → `python3 audio.py` → loudnorm I=-14 → mux into `clean.mp4` → burn the captions: `ffmpeg -i clean.mp4 -vf ass=captions.ass -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a copy SockDrop_EpN_FINAL.mp4`.
- Check frames of the finished file at about 10 moments before going on.

## 3b. Editing pass (required every episode, before hosting)
Justin asked for every episode to get a proper edit so it plays well as a Short. Do these in the code (scenes.py, captions.py, audio.py), re-render only the scenes you change, and check the result.
1. **Hook in second 1:** frame 0 is the most exciting moment already in motion, with big on-screen text, no slow fade-in. The first spoken line (8 words or fewer) starts by 0.3 s. Check frame 0 and the 1-second mark of the finished file specifically.
2. **Pacing:** no shot holds longer than about 3 s without a camera move, cut or new action. Add a quick punch-in (zoom 1.0→1.08 over about 0.15 s, using cam()) on every joke and reveal, and a short shake() on impacts.
3. **Captions:** they already pop in (scale animation in captions.py). Highlight 1-2 keywords per line in yellow, keep every caption to 2 lines or fewer, and keep them off characters' faces. If a caption covers a face in the contact sheet, move it with an ASS `\pos(540,y)` override for that line.
4. **Sound:** a whoosh on every hard cut, an impact sound on every hit, music ducked under voices (already in audio.py), the final mix at -14 LUFS with peaks no higher than -1.5 dB, and the one-second silence trick only where it is the joke.
5. **Loop:** the last 0.5 s has to flow into the first 0.5 s. The same dryer rumble continues across the seam, and the framing matches.
6. **Self-review:** make a 1-frame-per-second contact sheet of the finished, captioned file (`ffmpeg -i SockDrop_EpN_FINAL.mp4 -vf fps=1,scale=216:384,tile=8x7 review.png`), look at it with Read, and fix anything off-model, off-screen, overlapping or empty. Repeat until a picky viewer would scroll-stop and watch it again.

## 4. Host the file for Zapier (the `upload-test` branch)
GitHub releases and branch deletion are blocked for Claude, so one branch, `upload-test`, holds the current upload file. Each run replaces that file with a normal push (no force push).
- Make an upload copy to keep the repo small: `ffmpeg -i SockDrop_EpN_FINAL.mp4 -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p -c:a copy SockDrop_EpN.mp4` (aim for under 25 MB).
- `git clone --depth 1 --branch upload-test https://github.com/justin099022-bot/sock-drop /home/claude/upl` (run `find . -maxdepth 1 -name '*:*'` in the folder first, as add_repo says). Then `git rm -q --ignore-unmatch *.mp4`, copy in `SockDrop_EpN.mp4`, commit "Episode N upload file", and `git -c push.negotiate=true push origin upload-test`.
- Video URL for Zapier: `https://raw.githubusercontent.com/justin099022-bot/sock-drop/upload-test/SockDrop_EpN.mp4`. Check it with `curl -sI` and look for a 200 status.

## 5. Upload and publish through Zapier, with details written for THIS episode
Run `inspect_zapier_actions` (YouTubeV4CLIAPI, upload_video) first, then `execute_zapier_write_action` with:
- `title`: a new hook under 60 characters for this episode's story, one emoji at most.
- `description`: 2-3 teaser lines that don't give away the twist; then "SOCK DROP, Episode N: <title>. An original animated series with a new episode every two days. Follow so you don't lose Pip!"; then `#shorts #animation #cartoon #missingsocks #animatedseries #funnyshorts #familyfriendly #sockdrop` plus 1-2 hashtags for the episode's new character.
- `video`: the release download URL.
- `tags`: `youtube.tags` from the state file plus 2-4 for this episode.
- `category_id`: Film & Animation (resolve it with the dynamic enum; usually "1"). `made_for_kids`: true. `default_language` and `default_audio_language`: "en". `notify_subscribers`: true.
- Publish time: the next 12:00 AM America/New_York. Set `privacy_status` "private" and `publish_at` to that time in ISO 8601 with the offset (e.g. 2026-12-08T00:00:00-05:00). If Zapier or YouTube refuses `publish_at` (it is meant for Partner channels), use the fallback in `youtube.publish_mode` in the state file.
- Record the returned video id and the Shorts link `https://youtube.com/shorts/<id>`.
- Always pass `connection_id` `02da7d69-11a2-8ed7-bbbe-37d095da8c60` ("YouTube #3"). That is the only connection that reaches StreetFamee; Justin asked that only this one be used. Check that the upload result shows channelTitle "StreetFamee".
- AI-use disclosure: right after the upload, use the same connection's "Make API Mutating Request" (tool_name `youtube_make_api_mutating_request`): PUT `https://www.googleapis.com/youtube/v3/videos?part=status`, body `{"id":"<video id>","status":{"privacyStatus":"private","publishAt":"<same publish time in UTC, e.g. 2026-12-08T05:00:00Z>","selfDeclaredMadeForKids":true,"containsSyntheticMedia":true,"embeddable":true,"publicStatsViewable":true,"license":"youtube"}}` with header Content-Type application/json. Then GET `videos?part=status&id=<id>` (tool_name `youtube_make_api_get_request`) and check that publishAt, selfDeclaredMadeForKids and containsSyntheticMedia came back right. If the PUT fails, leave it and tell Justin the disclosure needs ticking in Studio.

## 6. Record it
- Copy the new `scenes.py` to `pipeline/episodes/epN_scenes.py` (and the voices LINES, captions list and any new art functions) so nothing is lost. Update `series_state.json`: last_episode_made, the episode entry (title, youtube_title, summary, status, video id, Shorts URL, publish time), remove it from `planned`, and add a `log` line. Commit and push to `main` (`git -c push.negotiate=true push`).
- Add a row to the "Episode log" section of the series bible doc: episode, title, publish date, one-line summary.
- Send Justin a short message: episode number, title, Shorts link and publish time, or exactly what blocked it.
- If something fails partway, push whatever is finished, set the status to describe it, and tell Justin. Never sign in, change account settings, or touch any other video on the channel.
