# Canyon Drift — notes for Claude

Read this first in every new session. It's the whole story of the game so far: what it is, how to work on it, how the
code is laid out, how it's tested, what Artem (the owner) decided and why, and what's still open. Brought up to date on
11 Dec 2026, after the one-finger pivot, the juice (live build `1797002757-8ee3`) and the start of **Canyon Drift Mini**.

**Two games in one repo** (since 11 Dec 2026, his ask: "2 different folders 1 is our project and the second is the
test of more minimal version"):

- **`classic/`**: the game this file is mostly about (everything below until **Canyon Drift Mini**). Its paths in this
  file (`index.html`, `tests/…`, `tools/…`, `assets/…`, `art/…`, `archive/…`) are all under `classic/`.
- **`mini/`**: a new, smaller game: 3D (WebGL) behind the car, a forest road, hold to overtake through traffic, scripted
  drifts, Gemini's art. See **Canyon Drift Mini**; its own paths are under `mini/`.

## Start here

### The project in a few lines

- **Classic, one file:** `classic/index.html` (~14,800 lines, one `<script>`, canvas 2D, no libraries, no build
  step), plus the art in `classic/assets/` and `classic/assets_night/`. A 9:16 portrait, top-down, night Japanese
  mountain-pass ("touge") drift game.
- **Mini, one file:** `mini/index.html` (~1,100 lines, raw WebGL1, no libraries), the art Gemini's (to come) in
  `mini/assets/`. See **Canyon Drift Mini**.
- **One finger** (since 11 Dec 2026, his pivot: "offline, minimalistic, satisfy, addictive one functionality game"). The
  AI drives and drifts in its own lane; the player **holds anywhere to swing out** into the other lane and lets go to
  come back. Passes, near misses and head-on misses score; **a car hit ends the run** (a card, Again, your best). On top:
  - 4× the traffic, in bunches;
  - no-passing zones (a double orange line) where the police may see you pass;
  - now and then a rival racer ahead who hunts you once you pass it;
  - the five skills;
  - fuel and gas stations.

  Points become money (10 = ¥1). The career, the Police chase mode, Tuning and the parking lots are gone from the game
  (see **One finger**).
- **The owner is Artem.** He's 19, from Israel, a Russian speaker, and writes quick casual English with typos. He plays
  the live build on his phone through a private Claude artifact, so every change is published there straight away (see
  **Live build**).
- **How the work goes.** Each message of his is a feature or a fix ("add tuning", "make the map … hills and
  downhills"). Each one is asked about with options when it's open, then built, tested headless, reviewed by a separate
  agent and fixed. Then it's written up here, pushed to `main`, published and shown to him with stills or a clip (see
  **How an update goes**).
- **Where it stands (11 Dec 2026).** The newest work is **the mini** (`mini/`), built and published with stand-in
  shapes (its own artifact, see **Canyon Drift Mini**); its art waits on him: he's to put `mini/gemini.md`'s four prompts into Gemini and send the sheets back
  (cut with `mini/tools/cut.py`). In the classic, the juice is the newest, published and reported. Before it, newest
  first:
  - one finger;
  - hills;
  - the chapter and Tuning screens redone;
  - Tuning;
  - the speedometer;
  - a look of its own for each area's lots;
  - fuel and gas stations;
  - roads v3;
  - forks and O's;
  - circuits;
  - the career's chapters and quests;
  - close-ups and the busted cutscene;
  - the police made harder;
  - the main screen and Police chase;
  - the AI going up the middle;
  - the skills.

### Setting up a session

```bash
bash classic/tests/serve.sh   # serves classic/ on http://localhost:8765 (safe to run again)
bash mini/tests/serve.sh      # serves mini/ on http://localhost:8770
```

- **The server dies** when the session's worker restarts (`ERR_CONNECTION_REFUSED`). Run it again.
- **Tests are Node on Playwright:** `NODE_PATH=$(npm root -g) node classic/tests/<folder>/<script>.js …` (from the
  repo root; the mini's are `mini/tests/*.js`).
  - Chromium is installed; launch it with `--use-gl=swiftshader`.
  - **Python Playwright isn't installed**, so the older `*.py` harnesses (`tests/hwy/`, part of `tests/live/`) don't run
    as they are. Port the one you need to Node, or use a newer Node script that does the same.
- **Other tools:** `ffmpeg` is at `/usr/bin/ffmpeg` (for clips from JPEG frames). `tools/` needs only numpy and
  Pillow.
- **2–4 cores** (`nproc` said 4 on 11 Dec 2026). Run one or two test scripts at a time. A long drive (`drivehits.js "1 2 3 4" 200`) takes about 10
  minutes; give it a long timeout or run it in the background.
- **Where files go.** Throwaway scripts, stills and clips go in the session's scratchpad, not the repo. `.gitignore`
  keeps test images and clips out; about 300 MB of them were never pushed.
- **Before writing a test,** look at **Test hooks** and **Testing**. Most of the game is reachable from
  `window.__drift`, and most kinds of check already have a script. `tests/hills/jumps.js` has the usual header: a
  seeded `Math.random`, no rAF, `D.advance`.

### How an update goes

Every feature since 4 Dec 2026 has gone this way. Keep to it.

1. **Ask first when it's open.**
   - Put 2–4 concrete options to him with `AskUserQuestion` (with previews for a screen), the one you'd pick first and
     marked "(Recommended)". He often picks several, or all of them.
   - A clear fix needs no question.
   - Ask what he liked before writing anything for Gemini (see **Gemini** under **Working with Artem**).
2. **Build** it in `index.html`:
   - the feature's numbers in one constants object (`HILL`, `FUELK`, `JNK`, `SKK` …);
   - functions named after it;
   - comments in plain English that say why;
   - a way to turn it off for tests (`TEST.*`, `?hills=0`, `JN.off`);
   - its state and functions on `window.__drift`.
3. **Test it headless** with its own script in `tests/<feature>/`, printing numbers (rates, hits, timings), not just
   "works". Then run the regressions, plus anything else the change touches. No page errors.
   - `classic/tests/live/drivehits.js "1 2 3 4" 200` (pace, drift share, wall and car hits)
   - `classic/tests/roads/forkdrive.js "1 2 3" 2`
   - `STOP=1 classic/tests/live/lotcars.js "1 5"`
   - `classic/tests/live/stoptap.js "1 5" 150 "2"`
   - `classic/tests/one/run.js "1 2 3 4" 120 bot` (one finger, as he plays it)
   - the mini: `mini/tests/run.js "1 2 3" 90 lazy` (0 crashes: the fair play; see **Canyon Drift Mini**)
4. **Look at it.**
   - Stills at 412×868 and 360×640 (DPR 2 for ones he'll see).
   - A clip for anything that moves (frames → `ffmpeg -framerate 30 -i f%04d.jpg -pix_fmt yuv420p out.mp4`).
5. **Have a separate agent review it.**
   - First prove it can see: plant one bug in a copy of the file and check the agent finds it.
   - Then it reviews the real change. Fix what it confirms; note anything unconfirmed under the feature.
   - Screens went through the session's `ui-consistency` skills: options agreed first, and a checker proved the same
     way.
6. **Write it up here:**
   - its section in the **Code map**;
   - its scripts and numbers under **Testing**;
   - his words and picks under **How the design got here**;
   - what's left under **Known issues**;
   - the hooks under **Test hooks**.
7. **Commit and push to `main`** (his rule; see **Git** below). End the message with the attribution lines the session
   gives.
8. **Publish:** `list_files` on the artifact, then `publish_files` with `index.html` alone, `path` the file in its
   folder and `as` `index.html` (see **Live build**). Add the new version to the table there, then commit and push
   that too.
9. **Tell him:** a few short bullets and the stills or clip (`SendUserFile`).

### Gotchas that cost time before

- **A stage's number isn't its kind.**
  - `p.stage` on a road point counts stages (1, 2, 3 …).
  - `stageKind(n) = STAGE_ORDER[(n - 1) % 4]` is its kind, an index into
    `STAGE_NAMES = ['Tarmac', 'Offroad', 'Sakura', 'Highway']`.
  - So stage 1 is Tarmac, 2 the Highway, 3 Sakura, 4 Offroad, 5 Tarmac again.
- **Screen positions:** `D.toScreen(x, y)` gives canvas px. For a screenshot, multiply by the screenshot's width over
  the canvas's. (The canvas was 893 px wide for a 412 px viewport at DPR 2 with `setQ(2)`.)
- **`setQ(0)`** makes the view infinitely tall and the road generator never stops. Use 0.5–2.
- **Under Playwright** (`navigator.webdriver`) the game changes so the older tests keep their timings. Switch back what
  your test is about:
  - **one finger is off** (the old game: the AI alone, lots, racers, the career): load with `?one=1` for the game as
    he plays it (`ONEK.on`); `?one=0` turns it off in a browser too;
  - no main screen (`MENU.on`);
  - every lot with a racer you can pay is stopped at without asking (`TEST.autoStop`);
  - no fuel (`TEST.noFuel`);
  - no close-ups (`TEST.cine`).
- **Stepping:** set `window.requestAnimationFrame = () => 0`, then call `D.advance(sec)`. Wait for `D.ready` after
  loading.
- **Holding your car:** `D.place(s, lat, v)` puts it on the road. Set `D.STUCK.me.s = null` after holding it still, or
  the stuck reset fires.
- **A circuit from a test:**
  1. `D.menuOpen('chap')`.
  2. `D.advance(2)`: the car must be parked first, or `menuPark` calls `trkLeave`.
  3. `D.trkLoad(c, k)`, where `k` is the quest's index in `CHAPS[c]` (`CHAPS[c][k].k === 'drift'` or `'cam'`).
  4. Wait for `D.trkReady()`.
  5. `D.trkGo()`.
- **Out-of-date scripts.**
  - `tests/live/menu.js` and `tests/live/track.js` predate the chapter screen's mountain route (a tap on a stop only
    picks it now).
  - `tests/tune/*` is for Tuning, removed 11 Dec 2026; `tests/live/chapter.js` and `menu.js` click main-screen tiles that
    are gone (Career's chapter screen, Police chase, Tuning). The chapter screen and circuits still open through the
    hooks (`menuOpen('chap')`, `trkLoad`) in the old game.
  - About 100 of the older scripts under `tests/` still point at `/home/claude/drift/game` or `/tmp/phys/...`. Fix the
    paths before running one.
- **The road behind is dropped,** so a test that visits places along the road has to go in order. `ensureRoadTo(s)`
  makes the road further on.
- **Git:** the session's own instructions may name a `claude/...` branch and ask for a pull request. Artem's rule wins:
  push straight to `main`, with no branches and no PRs.
- **A stop hook** asks you to commit and push anything uncommitted when you finish a turn.
- **Money is his.** Don't add prices, rewards or rates; show his numbers (see **Working with Artem**).

### What's where in this file

- **The game:** **What the game is**, **Live build** (versions, how to publish), **Run it** (controls, saves),
  **Repo layout**.
- **Code map:**
  - one finger (the game since 11 Dec 2026: the hold, the run, bunches, no-passing zones, the racer who hunts you);
  - the world (roads, lots, tunnels, side tracks, forks and O's, rendering);
  - the car and the driver;
  - traffic and police;
  - money, lots, racers and skills;
  - the main screen and Police chase;
  - career chapters and quests;
  - circuits;
  - fuel;
  - tuning (removed);
  - hills;
  - the living night;
  - the HUD's style;
  - test hooks.
- **Testing:** setup, every script and the numbers each gave.
- **Artem:** **Working with Artem**, **How the design got here** (his decisions, in order), **Known issues and ideas**.
- **Canyon Drift Mini** (`mini/`, at the end): what it is, its artifact, the code, the fair play, Gemini's art, tests
  and numbers, hooks, his picks, what's left.

## What the game is

- A **9:16 portrait, top-down, night "touge" drift game** in one file, `index.html`. It uses plain canvas 2D, with no
  libraries and no build step.
- **One finger** (since 11 Dec 2026; see **One finger**). An **AI driver drifts** along an endless, randomly generated
  road, in its own lane. The player **holds anywhere** (a finger, Space or ←) to swing out into the other lane, and lets
  go to come back; on the bridge, holding slides you across its four lanes to the left and letting go back to the right.
  - Passing a car scores; a **near miss** (close, side to side) or a **head-on miss** (a car coming, passed close)
    scores more and raises the combo. Points become money (**10 points = ¥1**).
  - **A car hit ends the run**: a card (how far, near misses, passes, your best) and Again.
  - **4× the traffic**, in bunches with gaps between, so there's room to pass.
  - The centre line is **dashed** where passing's allowed and a **double orange line** where it isn't (bends you can't see
    round, crests, forks, O's, tunnels): pass there and the police may see you (35%) and chase you (2 stars at most).
  - Now and then a **rival racer** dawdles in your lane ahead; pass it and it hunts you: get 100 m ahead to lose it, or
    it rams you and the run's over.
  - The five **skills** (see **Skills**) and **fuel** stay.
- Before 11 Dec 2026 it was an **incremental / idle game** (the AI alone, skills, parking lots where you raced rival
  drivers for bets, a career of chapters and quests, a Police chase mode, Tuning). Under Playwright it still is, unless
  `?one=1`: that's how the older tests run. The night shift (pay for the time you were away) is still there.
- It opens on a **main screen** (since 5 Dec 2026) over the live road; since 11 Dec 2026 it has one tile, **DRIVE**
  (your best run, START). Career (and its chapter screen), Police chase and Tuning are gone from it, Tuning from the
  code too. See **Main screen and Police chase**.
- **The areas** come round in a fixed order: `STAGE_ORDER = [0, 3, 2, 1]`.
  - **Tarmac (峠):** a forest mountain pass.
  - **Highway (橋):** a Japanese highway on a bridge over the sea at night, with 4 lanes each way, a wall in the
    middle and traffic. It's built for top-speed "swimming" (drifting between the cars).
  - **Sakura (桜):** cherry blossom night.
  - **Offroad (泥):** dirt and mud stages with less grip and enduro bikes.
  - About every 45 s the road **forks** (on Tarmac, Sakura and Offroad): an eye that splits and joins again (its legs
    winding), or a Y where one of the two roads runs into a tunnel (the side road or, half the time, yours); the AI takes
    either leg; traffic on both, with traffic lights for it (none on the dirt, which has no lamps either). On
    Tarmac and Sakura it now and then makes an **O** (four sizes), passing over itself on a bridge with lanterns, flags
    and a banner (since 7 Dec 2026; see **Forks and O's**).
- **Fuel** (since 8 Dec 2026): a tank lasts about 30 minutes of driving; under half the car pulls in at the next **gas
  station** by itself (a short loop off the road on Tarmac and Sakura, about every 2 minutes) and the cash pays for the
  fill (¥5,000 a tank); empty, it crawls on to the next one. See **Fuel and gas stations**.
- **Live build:** a private Claude artifact he plays on his phone; see **Live build**.

## Live build

- **The artifact:** "Canyon Drift", private to Artem: https://claude.ai/artifact/8KZQJphz9t3WpPHrtPwAyk (slug
  `3b4753ab-15f9-497f-b3ee-60b579de600f`, read mode `owner`). He plays it on his phone.
- **Publishing:**
  1. Call `list_files` on the slug first (load its schema with `ToolSearch`).
  2. Call `publish_files` with `index.html` alone (`path` `/home/user/canyon-drift/classic/index.html`, `as`
     `index.html`), and `base_version` set to the live version. The assets are already uploaded.
  3. Send an asset again only if it changed. A new asset goes with `as` set to its path, e.g. `assets/menu_tune.webp`.
  4. The result gives the new version id: add it to the table below and push.
- **Version ids:** an id starts with the Unix time it was published (`1796863756` is 10 Dec 2026, 00:49 UTC).
- **A docs-only change** (this file, tests) needs no publish.

Published versions, newest first (times UTC):

| Version | Published | What came in |
|---|---|---|
| `1797002757-8ee3` | 11 Dec 15:25 | **Live now.** The juice's last fix: a wreck spinning out scores nothing (it carried the combo into the next run). |
| `1797002584-b508` | 11 Dec 15:23 | The juice: near-miss hit-stops, sparks and stamped words, the speed rush, combo fever from ×5, crash drama (WRECKED), the phone's buzz (see **The juice**), with the review's fixes. |
| `1796999085-b1ec` | 11 Dec 14:24 | One finger: hold to swing out through 4× traffic, near misses, a crash ends the run; no-passing zones and the police; the racer who hunts you; career, Police chase, Tuning and the lots gone (see **One finger**), with both reviews' fixes. |
| `1796863756-702a` | 10 Dec 00:49 | Hills: climbs, dips and jumps, rock cuttings and drops, gradient signs, blind crests (see **Hills**), with the review's fixes. |
| `1796774425-012c` | 9 Dec 00:00 | The chapter screen as a mountain route and the Tuning screen as the car with callouts (see **Career chapters and quests** and **Tuning**). |
| `1796771545-e2ec` | 8 Dec 23:12 | Tuning: six parts in five stages, paint, rims, a wing and underglow; free for now. |
| `1796769800-f746` | 8 Dec 22:43 | The speedometer, bottom right (`SPD`). |
| `1796769366-7d5a` | 8 Dec 22:36 | A look of its own for each area's lots (see **Lots, one look per area**). |
| `1796767129-4711` | 8 Dec 21:58 | The fuel review's fixes. |
| `1796766636-0e0d` | 8 Dec 21:50 | Fuel and gas stations: a 30-minute tank; under half, the car pulls in by itself at a station off Tarmac and Sakura roads; the cash pays; a crawl on empty (see **Fuel and gas stations**). |
| `1796727204-ad3b` | 8 Dec 10:53 | Roads v3: gentle 15–65° bends, a fork every ~45 s, winding Y branches, eyes with planned legs, half the Y's with your own road through a tunnel, no lamps or traffic lights on the dirt. Also the police driving on at traffic pace after a chase, and the hidden car sinking into the dark. |
| `1796682728-eddb` | 7 Dec 22:32 | Forks and O's v2: a fork about every minute (an eye that splits and joins again, or a Y into a tunnel; on the dirt too; the AI taking either leg); traffic lights for the traffic only; O's in four sizes; the bridge with the camera pulling out, wind, lanterns, flags and a banner. Then the review's fixes. |
| `1796678018-d41e` | 7 Dec 21:13 | The forks' fixes after a review: a slide into the island's rail is a scrape, not "lost up the branch". |
| `1796677811-62a7` | 7 Dec 21:10 | Forks into a tunnel, and O's over themselves on a bridge (see **Forks and O's**). |
| `1796668544-52dc` | 7 Dec 18:35 | The circuits: drift quests on the DRIFT LOOP and camera quests on the SPEED RING, with a load screen, a countdown, laps and a map. (`1796668505-b8c2` went up 39 s before it.) |
| `1796665134-01ea` | 7 Dec 17:38 | The career in 6 chapters of 4 racers, with 4 quests each (drift, speed camera, time to the next lot, police, bounty) opening the boss, and the chapter screen behind Career. |
| `1796538980-670c` | 6 Dec 06:36 | Five looks for the close-ups and three for the busted cutscene, a different one each time. The racers parked in lots are solid (pull-outs and donuts go round them). |
| `1796471231-4b4c` | 5 Dec 11:47 | The close-ups' seals and labels tidied after a check. |
| `1796471007-ad00` | 5 Dec 11:43 | Roadblocks on the asphalt, the barrier rammed past spikes, the close-ups, the busted cutscene and the driver's chase knowledge (`CHK`). |
| `1796467746-fd89` | 5 Dec 10:49 | Gemini's helicopter, rotor, barrier and spike strip (`assets/cop_*.png` uploaded with it). |
| `1796462235-8a1a` | 5 Dec 09:17 | The police, harder: cooldown and hiding on dark side roads and bridge bays, backup, roadblocks, spike strips, the helicopter. Also rare shortcuts, and the main screen's tap without zoom. |
| `1796457658-35c2` | 5 Dec 08:00 | The main screen's animations (the name's letters, the tiles, texts and bars coming in, press and tap effects, the tile growing into the road), and the car starting parked in a lot under it. |
| `1796455862-e414` | 5 Dec 07:31 | The main screen's tiles are Gemini's photos (his "this"; `assets/menu_*.webp` uploaded with it). |
| `1796450667-bfcd` | 5 Dec 06:04 | The main screen redone in black with the game's cars (his "no japanes style"). |
| `1796450045-b1c4` | 5 Dec 05:54 | The main screen (Continue career with the % of racers beaten, Police chase, Tuning locked) and the Police chase run. |
| `1796418493-32de` | 4 Dec 21:08 | The AI now and then goes up the middle between a car ahead and one coming (`SPLIT`). |
| `1796416877-94fa` | 4 Dec 20:41 | 5 skills in a row at the bottom left, each button one of Gemini's hand-drawn tiles with a coloured-pencil grain (`assets/skill_art.png`), and Gemini's effect frames (`skill_fx.png`), both uploaded with it (the old `skill_icons.png` and `skill_tiles.png` removed). |
| `1796415107-8abd` … `1796416672-b8f2` | 4 Dec 20:11–20:37 | The skill row moved and resized as he asked, one publish each (`-8abd`, `-53a3`, `-ce29`, `-747a`, `-fd61`, `-b8f2`): pencil tiles at 40 u and 0.8 opacity, a column down the left, half the size, then back to the foot at 33 u. |
| `1796413027-ce3a` | 4 Dec 19:37 | Gemini's first skill art: icons, tiles and effect frames. |
| `1796396346-b2bc` | 4 Dec 14:59 | The skills: the AI always drives and the player fires them (his first five, then nine more with effects, on a bar of 14 rounded tiles). Also: the lab's brain v35 shipped to every player (`SHIPPED`); no more head-on deadlocks in mountain traffic; Stop at a lot always pulls in; the stuck reset; the "Lots: ask" switch. (The Tune panel was built and removed before it.) |
| `1796383959-a065` | 4 Dec 11:32 | The lot question at every lot, the world slowed while it's up. |
| `1796383599-694e` | 4 Dec 11:26 | "Stop at the lot?" at the foot of the screen, Stop / Continue. |
| `1796382731-2164` | 4 Dec 11:12 | Smaller animals, seen only on the road; the racers' stats in figures; a small rippling beep; the racer's gap stroke and name tag. |
| `1796378447-8b17` | 4 Dec 10:00 | Both lanes are the AI's on mountain roads; the animals and the horn's sound waves (Gemini art). |
| `1796373665-b6ab` | 4 Dec 08:41 | His 10-point list: traffic, police and racers on the road; the horn and traffic styles; the free highway lane; first over the line wins; a living night. |

The 4 Dec rows before 20:11 are pieced together from the commit messages; the notes then kept only the latest version.

## Run it

```bash
python3 -m http.server 8765        # from classic/ (or, from the repo root: bash classic/tests/serve.sh)
# open http://localhost:8765/index.html in a phone-sized window, e.g. 412x868
```

- Serve it over HTTP. On `file://` the racers' car pictures can't be repainted, because the game reads their pixels
  back.
- `?seed=N` fixes the world.
- `?one=1` / `?one=0`: one finger on or off (it's on by default, off under Playwright).
- **Controls (one finger):**
  - **Hold anywhere** (a finger on the road, **Space** or **←**) to swing out into the other lane; let go to come back.
    On the bridge, holding slides you left across the lanes and letting go back to the right.
  - Tap a tile in the skill row at the bottom left, or press its key (**1–5**, left to right), to fire a skill (**N** is
    Nitro too, while it's one of the five).
  - **C** for the next car (two fingers no longer: a second finger is still just holding).
  - The main screen: tap DRIVE, or **Enter**. On the road the vermilion seal with three lines at the top left (under the
    fps), or **Esc**, brings it back (and ends the run). After a crash: **Enter** is Again, **Esc** the main screen.
- **Controls (the old game, `?one=0`):** the AI drives alone; tap with two fingers for the next car; the main screen's
  DRIVE drives on.
  - **L** turns the AI lab on and off; **F** changes the lab's speed.
  - At a lot: **← / →** or swipe to look through the racers. Tap **Race**, or press **Enter** or tap **Drive on** to
    leave.
- Saves live in `localStorage`:
  - `canyonDriftSave`: cash, rate, earned, car and the rest of the economy.
  - `canyonDriftCar`: which car you're in.
  - `canyonDriftLab`: the AI lab's state.
  - `canyonDriftAsk`: `'0'` when the lot question is switched off ("Lots: skip").
  - `canyonDriftChase`: your best Police chase run, `{t, esc}` (the longest, and its escapes).
  - `canyonDriftRun`: your best one-finger run, `{m, near}` (metres, its near misses), since 11 Dec 2026.
  - `canyonDriftTune` (8–11 Dec 2026, Tuning) is no longer read; an old one just sits there.
  - `canyonDriftQuest`: the career's quests done, `{v: 1, d: ["c.k", …]}` (chapter, quest).
  - The tank is in `canyonDriftSave` as `fu` (0–1), since 8 Dec 2026; a save without it starts at `FUELK.start`.
  - The racers you've beaten are in `canyonDriftSave` as `bt` (`ECON.beat`, racer indices), since 5 Dec 2026; wins
    before that weren't recorded, so an older save starts at 0%.

## Repo layout

All the paths in this table but `CLAUDE.md`, `mini/` and `classic/` itself are under `classic/`.

| Path | What |
|---|---|
| `CLAUDE.md` | These notes (the repo root). |
| `mini/` | **Canyon Drift Mini** (see its section): `index.html` (the game), `assets/` (Gemini's pictures once cut, and `art.json` listing them), `tools/cut.py` (the cutter), `gemini.md` (the four prompts), `tests/` (`serve.sh` on 8770, `run.js`, `shots.js`). |
| `classic/` | Everything below. Moved here 11 Dec 2026 (`git mv`, history kept); nothing in it changed but `tests/serve.sh`'s comment. |
| `index.html` | The whole game (~14,800 lines, one `<script>`). Search for names: line numbers drift. |
| `assets/` | Sprites (cars, traffic, police, offroad bikes, trees, leaves, textures), the HUD fonts (`hud_dela.woff2` = Dela Gothic One, `hud_yuji.woff2` = Yuji Boku, cut down to the kanji the HUD uses, licence in `hud_fonts_OFL.txt`), `hud_waves.png` (the horn's three curved lines, cut into three frames: inner, middle, outer), the skills' Gemini art (`skill_art.png` 4 × 4 hand-drawn tiles of 192 px with a pencil grain, `skill_fx.png` 5 × 5 effect frames of 192 px), the main screen's Gemini photos (`menu_career.webp`, `menu_chase.webp`, `menu_tune.webp`), the police's Gemini pieces (`cop_heli.png` the helicopter's body, `cop_rotor.png` its rotor, `cop_bar.png` a barrier seen from its front, `cop_spikes.png` a spike strip) and `assets/rivals/rNN_q.webp` (each racer's car, 3/4 view) plus `rNN_t.webp` (top view). |
| `assets_night/` | Night art: buildings, sakura trees and canopy, pines, rocks, bushes, ground textures, and `animals.png` (12 frames, 128 px: deer, fox, tanuki, boar, owl, cat, each standing and moving; `animals.json` lists them). |
| `art/` | Source art. `gemini/` has the raw Gemini sheets and their cut-outs (buildings, police, sakura, offroad, `animals/animals_sheet.jpg`, `hud/horn_sheet.jpg`, `menu/tiles_v1.webp` (the main screen's three tiles), `police/police_sheet.webp` (the helicopter, rotor, barrier and spike strip), and the prompts, e.g. `prompts_menu.md`, `prompts_police.md`). `src_img/` has older sprite sources. `refs/` has the racers' sources, the 24-car review sheets and `rivals_manifest.json`. Also `cars_ref.png` and `style_ref.png`, the look references for sprites. |
| `tools/` | Python cutters that turn Gemini sheets into sprites (`cut_*.py`, `recolor` and `review_sheet.py`; `cut_skills.py` for the skills' tiles (with the pencil grain) and effects, numpy and Pillow only; `cut_animals.py` makes `animals.png` and `hud_waves.png`; `cut_menu.py` cuts the main screen's three photos; `cut_police.py` cuts the police sheet, finding its four parts by shape). `tools/patches/` holds old one-off patch scripts, kept as history only; they're already applied. |
| `tests/` | Playwright test harnesses from the working sessions; see **Testing**. By folder: `hwy/` (43, the highway AI, mostly Python), `live/` (54, Node `.js` and Python: driving, traffic, lots, skills, the police, the main screen, quests, circuits), `roads/` (7, forks and O's), `hills/` (3), `fuel/` (1), `lots/` (1), `one/` (1, the one-finger run), `tune/` (2, Tuning: removed, out of date), `racers/` (9, lots and races, Python), `shop/` (3, the switched-off shop), `fontbuild2/` (the HUD font cut). `serve.sh` serves the game. The ~170 scripts at the top level are one-offs from the first sessions (physics, look, perf, the lab), kept as history. About 100 scripts still have the old absolute paths (`/home/claude/drift/game`, `/tmp/phys/...`), so fix the paths before running one. Python Playwright isn't installed in these sessions; the Node scripts run as they are. |
| `archive/` | Old versions: `index_v1…v23` backups, `harbor_build/` (the night-harbor area Artem rejected), `oldtest/` and `assets_flat/` (old daytime art the game no longer loads). |

Not pushed: about 300 MB of throwaway preview screenshots and clips from the working sessions.

## Code map (`classic/index.html`)

Line numbers drift as the file grows; search for the names. Comments are in plain English and explain the why.

### One finger (11 Dec 2026)

Artem: "We need to make our game as an offline, minimalistic, satisfy, addictive one functionality game… something that
will depend on the player and it won't be fully automatic driving." Of four ideas he picked **swing out through
traffic**, then: "Remove carrier mode screen, police mode screen and tuning. Police and enemies can race you randomly if
you lucky and you surpassed them in the traffic. Police is also randomly spawned if they catch you doing surpassing in
the double lane zone, there's gonna be a line that is like - - - - there u can surpasse legally but in ====== it's
illegal to surpasse. Ofc make much more traffic like 4 times more. But the tuning remove it at all." His picks: keep the
skills row and fuel (not the lots); the bridge kept, weaving its lanes; a crash ends the run (Again); the racer "start
driving behind you very aggressive and he will try to catch you. If you won and he got 100 metres behind then you earn
respect points (don't focus on the respect idea for now). The enemy goal is to catch you and make you crash."

- **On and off** (`ONEK.on`): on by default; `?one=0` off; under Playwright off unless `?one=1`, so the older tests
  drive the old game. `oneOn()` is `ONEK.on` outside the lab and circuits. `TRAF.n` and `TRAFH.n` × `ONEK.traf` (4), the
  bridge's free lane off (`TRAFH.free = -1`).
- **The hold** (`ONE`, `oneUpdate`, `oneLanes`): a finger anywhere on the road (`pointers`), Space or ← holds
  (`ONE.hold`, only with the run on and the main screen gone; `ONE.taps` counts holds, `ONE.held` the seconds). `ONE.lat`
  is the line the driver aims for: it slides left at `rate` 170 px/s (on the bridge `rateH` 240) while held, and back
  right at `rate` (`backH` 110 on the bridge, so a short hold puts you a lane or two over), clamped to `oneLanes(s)`:
  the two lanes' middles on a mountain road (±max(`TRAF.lane`, 0.48 × hw)), the bridge's outer lanes
  (`hwyLane(0)`, `hwyLane(3)`) blended in by `hwy`. `ONE.drive` (the AI driving the lane): `oneOn()`, not on a side
  track or station (`SD.st`), in a lot, held after a bust, or on the card; off, `ONE.lat` follows the car.
- **The driver held to it** (in `pathRate`, `planDrive`, `speedTarget`, `trafficPlan`, `aiDrive`, all `!LAB.ghost`):
  the goal line is `ONE.lat`; it's held harder (`wnK` 1.6 × the line's stiffness, `aK` 1.4 × its lateral pull); the slide
  is at most `slip` 0.3 rad; no manji or swim; a bend's speed planned for the lane's own radius and a little in hand
  (`bendK` 0.9). Over the speed it can follow at by more than `brkV` 12 px/s, the slide is cut so the brakes bite (in a
  slide they hardly do: a rear-ending at 28 km/h before). `trafficPlan` hands over to `onePlan`: no going round
  anything, only a follow cap for a car in the strip it's in (or moving into it within 260 px) going its way or stood;
  cars coming are your lookout. It straightens up to stop below 90 px/s of cap.
- **Bunches** (`oneSpawn`, from `spawnTraffic`; `way` 0.45 of them going your way, `size` the weights of 1–4 cars each
  way, `bGap` 60–150 px nose to tail, `bSep` 650–1,500 px clear before the next bunch in that lane, `lead` 0.82: a bunch
  going your way is led by a slow car). 4× spread evenly left no gap to pass in. Live cars within 1,500 px: 9–15
  (6.7–7.7 at 1×). `ONE.bunch` is the bunch being laid each way.
- **Scoring** (`oneMeet`, from `updateTraffic`'s pass check while `ONE.drive`): a car going your way passed: `pass` 200
  points; passed within `near` 22 px side to side: + `nearP` 1,000 ("Close pass"); one coming passed that close:
  `headP` 2,500 ("Head-on miss"); all × the combo × `cashMult()`. A near or head-on miss raises the combo. The chain
  banks after `bank` 2.6 s with no slide or pass (`scoreUpdate`). Those numbers are mine, his to change (economy).
- **The run** (`CHASE` reused: `chaseStart`, `chaseUpdate`, `oneRun`, `oneOver`, `oneAgain`, `RUN_KEY`). It starts by
  itself once the main screen's gone (`chaseUpdate`), from where the car is (no lots to park in): `oneAgain` fades the
  traffic within `again` 700 px and puts the car 30 px on in the right lane at 160 px/s. `CHASE.d` (px up the road),
  `near`, `head`, `pass`, `t`. Over (`oneOver(why)`: `crash` a hit of `hit` 40 or more (`onCarHit`), `racer` the hunter
  touched you (`collideTraffic`), `bust` (`chaseBusted`)): the car brakes to a stop, the world at `slowK` 0.35 for
  `stopT` 1.3 real s (`CHASE.over.a` counts real seconds), then the card. The best is saved as `canyonDriftRun` `{m,
  near}` (`CHASE.best1`). No police fine or escape bonus in a run (they never paid in a chase run).
- **The HUD** (`drawRunHud`, in `drawChaseHud`): bottom right where the lots switch sat, how far (`fmtKm`) and the near
  misses (near + head-on) by a 走 seal; on the first run, till the first hold, a breathing hint over it ("Hold anywhere:
  swing out" / "Let go: back in your lane"; not while a racer's chasing). Pops stack, newest on top (`p.ky`). **The card**
  (`drawChaseOver` with `o.one`): Crashed / Taken out (敗) or Busted (捕), "N near misses, M passes", "New best (was …)" /
  "Your first run" / "Best …", the distance big; Again and "Main screen ›" (Enter, Esc). The stage banner waits while
  it's up.
- **No passing** (`NPK`, `npRaw`, `npBlk`, `npAt(s)`; caches `NPR`, `NPC`): per block of `blk` 24 road points, no
  passing where the road bends sharper than `k` 0.0028 within `look` 100 px before to 260 after, within `crest` 260 px of a
  hill's or jump's top, within `fork` 260 px of a fork's ends or on an O, in a tunnel; a legal stretch shorter than
  `minRun` 3 blocks is no passing too. None on the dirt or the bridge. Painted in the night bake (the centre line, one
  finger only): white dashes (`dash` 30 of every 64 px) where passing's legal, a double solid orange line (±3.4 px)
  where it isn't; the O's bridge deck the double line. **Passing on it** (`oneIllegal`, from `oneMeet`: a car going your
  way passed while you're out past the middle): "Passed on a double line"; one time in `copP` 0.35 (no chase or
  cooldown on) `offence()` starts a chase ("Seen passing on a double line!"). The chase is the usual one (cooldown and
  hiding, backup) but capped at `ONEK.stars` 2 (`addStar`): no roadblocks or helicopter, which one finger can't steer
  round. Busted ends the run. No speed cameras (`camOf`) and no lot police (`copLots`) in one finger.
- **The racer who hunts you** (`HUNT`, `HUNTK`, `huntSpawn`, `huntUpdate`, `huntLine`, `huntClear`, `huntDrop`,
  `huntOn`, `drawHuntTag`): first after `first` 40–70 s of a run, then every `every` 60–110 s after the last went (not
  with the police on you, on a side track, or wanting fuel). One of the 24 racers (its own car art, `tc.art`, and wing)
  is put in your lane `ahead` 1,100–1,600 px up the road, out of sight, not near the bridge, the dirt or a tunnel, as a
  traffic car marked `bty` (never makes way, not dropped out of sight) with `tc.hunt` `{st, ri, t, gap}`. **ahead**: it
  dawdles at `slow` 0.5 of the cruise; never passed in `wait` 45 s, it drives on as traffic; left `giveUp` 3,200 px
  behind, dropped. **chase**, once you're 20 px past it ("X is after you!", a close-up `CINET.hunt`): `react` 1.5 s at
  its old pace, then your speed (`k` 1) + up to `catch` 50 px/s, less the further back it is (none at `lose`); within
  `near` 300 px, your speed + `creep` 25 px/s (×0.4–1, slower the closer), so you've a moment; within `ram` 420 px and in
  your lane it aims at you and ignores the cars past you (it pushes into you in a queue); out after you only with
  nothing coming for `look` 800 px (`huntClear`), so a brave pass shakes it off; it passes slow cars that way too.
  `aLat` 300, `acc` 300: its lateral and forward pull. It doesn't brake for you. Touching you: "Taken out!" (`racer`).
  `lose` 1,333 px (100 m) ahead: "You lost X!" (`HUNT.n.won`; the respect points he mentioned aren't built). Over its car
  its seal and first name; while it hunts, a gap stroke above the run HUD ("Name 18 / 100 m", filling gold). `HUNT.n`
  counts met, chase, won, lost.
- **No lots** (`rCut`, `stageCut`, `CUT_S`): where the generator would lay a lot it lays the same straight and the area
  changes there (`stageLot` is `stageCut` for a lot). Stage bounds and bridges are where they were (seed 3, 120,000 px:
  the same bounds; 0 lots against 13). So no racers at lots, no races, no lot question, no Stop.
- **What's gone from the game:** the career (chapter screen, quests, circuits), the Police chase mode (its tile; `CHASE`
  is the run now), Tuning (the code too, see **Tuning**), the lots, the horn's effect on traffic (`trafHonked` returns:
  the beep is only a beep), two fingers for the next car. The old code for the career, circuits and lots is still in the
  file, behind `?one=0` (the older tests use it); it can go once he's sure.

### The juice (11 Dec 2026)

Artem: "Can u to make the game more with effect like it's an ADHD satisfying aggressive driving game". Asked, he picked
all four effects (near-miss hits, the speed rush, combo fever, crash drama), the phone's buzz for sound (no synthesized
sounds) and "Loud". Looks and feel only: not a point or a yen more. One finger's run only (`juiceOn()`: `JUICE.on`
(`ONEK.on`, not `?fx=0`), not `TEST.noJuice`, `oneOn()`), so the old game under Playwright is as it was. Its own random
numbers (`JR = seeded(911)`), so the game's stay the same. Numbers in `JK` (near-miss ones are pairs: [close pass,
head-on miss]); state in `JUICE` (`JUICE.n` counts for tests).

- **Near-miss hits** (`juiceNear(tc, head)`, from `oneMeet` when `near`):
  - a **hit-stop** (`juiceStop`, `juiceFreeze`, `JUICE.hs`): the world at `stop` 0.05 of its pace for `hold`
    0.07 / 0.1 real s, back up over `out` 0.14; not again within `gap` 0.25 s. `update` multiplies it into the pace
    (`SLOW.k = SLOW.b × juiceStop(rdt)`; `SLOW.b` is the old eased slow-mo);
  - a jolt (`shake`), the camera punched in (`JUICE.punch`, `punch`, through `juiceZoom` in `updateCamera`) and knocked
    back along your velocity (`kick` px, so the car surges up the screen);
  - sparks off your side toward the car (`sparks`, into the game's `sparks` with a width `w` and a longer trail `k`:
    `drawSparks` reads both);
  - two white streaks down that side (`JUICE.streaks`, `streak` px);
  - a **word stamped in** below your car (`juiceStamp`, `JWORDS`: a shuffled bag per kind, never the last one twice;
    `near` 10 words, `head` 7, `fever` 6 once the combo's at `fever`), in one of three looks by turns (`slam`, `snap`
    from the side, `shake`), with "xN COMBO" / "xN FEVER" under it; a new one knocks the last off; at most 3;
  - the buzz (`juiceBuzz`: `navigator.vibrate`, `buzz.near` 30 ms, `buzz.head` a triple; not under webdriver).
- **The speed rush** (`JUICE.rush` 0–1: from `v0` 190 px/s to `v1` 470, × `base` 0.7 + `comboK` 0.6 × how far the combo
  has got): lines of air rushing past at the screen's edges (`JUICE.lines`, screen px and real time, `lines` a second at
  full, tapered sprites, a few vermilion and gold, more in fever), the camera out by up to `zOut` 5%, and the light
  smeared (`drawJuiceHigh`): the lamps (`ch.lamps`, as the moths: not the sakura's canopy lights, bulbs or drums) along your way, the traffic's tail lights red and
  the headlights of cars coming white, by how they move against you (`blur` s of it at full). Not under the card.
- **Combo fever** (`JUICE.fever` 0–1: the combo at `fever` 5 or more with a chain going): the edges pulsing red on the
  beat (`juiceEdge`, cached per size, `edge`, `bpm` 132, `JUICE.beat`), the picture warmer and harder (a `soft-light`
  fill of `#ff5a30` at `warm` 0.4; skipped at `TIER` 2+; a `saturation` fill turned the night's blue road purple), a
  fire trail off the back (`JUICE.fire`, `fire` puffs a second), the combo seal in `drawScore` pumping on the beat
  (`pump`) with a red glow behind it.
- **Crash drama** (`juiceCrash`; `oneOver` sets `JUICE.want` = `crash` or `racer`, and `onCarHit` calls it where the
  cars touched, or `juiceUpdate` at the car if there was no touch): a freeze (`wHold` 0.12 real s), then the world at
  `slow` 0.25 (`update`'s slow-mo while `CHASE.over` is a juice one), a white flash, `cam.shake` 1, a punch; the car
  spun (`car.w` + `spinW` 9 rad/s on the way it was turning, its tyres at `spinGrip` 0.18 in `drive` for `spinT` 0.6
  game s; `scoreUpdate` scores no drift once a run's over, so the spin pays nothing); the fever drained under the flash; glass and parts thrown (`JUICE.debris`: `glass` 34 + `parts` 16, half at a lower tier, at most 120; up,
  down, sliding to a stop, their shadows, glass glinting); 26 sparks; **WRECKED** (or **TAKEN OUT** by the racer) slammed
  down on a dark band with spatter, a vermilion stroke and the 敗 seal (`JUICE.wreck`, gone as the card comes in); the
  card after `cardT` 1.9 real s (`ONEK.stopT` 1.3 without the juice). A bust keeps the old way (the busted cutscene).
  The buzz: `buzz.crash`.
- **Again** (`oneAgain`) clears the spin, the wreck, the words, the streaks, the fire, the glass and parts, the lines,
  the flash and the punch. Under a run's card the stuck
  reset no longer fires (it jumped the wrecked car on 133 px).
- **Drawn** (in `render`): `drawJuiceLow` (fire, streaks) after the trails, under the cars; `drawJuiceHigh` (smeared
  lights, debris) after the sparks (on an O's bridge in each level's pass: cars by `jnDrawn`, debris by its `lv`, the
  lamps once, under the deck); `drawJuiceOverlay` (fever's colour and
  edges, the lines, the flash) after `drawSkillOverlay`; `drawJuiceHud` (the words, WRECKED) before the card. Words sit
  92 u below your car, kept between the score's pops and the skill row (`HUDL.pop`, `askSetLayout`, `skLayout`).

### World

- **Road generation.**
  - The road is a polyline in `road.pts`. Each point carries `s, x, y, a, tx/ty, nx/ny`, the widths `hw/wl/wr`, the
    curvature `k/ks`, `stage`, `dirt`, `hwy` and `onc`.
  - `roadAt(s)` returns a shared point (`RP`). Other helpers: `idxAtS`, `ensureRoadTo`, `finalizeWidths`.
  - The bend makers: `hook`, `switchbacks`, `steps`, `bigHook`, `bends` (`ROAD_MIX`). Sakura gets linked bends; the
    highway gets long gentle bends and nothing sharp.
  - **Gentle bends** (`BENDS`, `bends`; Artem, 8 Dec 2026: "the roads is mostly like a 90deg, 180deg roads, sometimes we
    need like 20deg or like 60deg"): 2–4 bends of 15–65° (`a`, radians), `R` 240–600, straights `L` 100–360 between, the
    way flipped at `flip` 0.65, heading kept within `max` of up. 26% of Tarmac/Offroad features, 20% of Sakura's. `steps`'
    corners are 45–90° now (were 90° only). `gen.js`'s histogram (4 × 120,000 px, bends tighter than R 2,000):
    <30° 112, 30–60° 165, 60–100° 98, 100–150° 35, >150° 59 (before: 75, 98, 136, 45, 87; ≤60° from 39% to 59%).
  - Stage ranges are kept in `gen.dirt`, `gen.sak` and `gen.hwy`. `rangeAt` and `hwyAt(s)` blend between them.
  - `DIRT` and `HWY` are the stage settings. `HWY.stage` is 14,000 px; `HWY.lane` is 60 and `HWY.n` is 4.
- **Lots ("pads").** Parking lots with painted circles: `stageLot`, `padWidths`, `lotNear`.
  - On the bridge the lot is a separate parking area beside the lanes: `padAside`, `pd.off`, and `PA` for its gap,
    flat stretch and taper. That keeps traffic from driving through it.
  - **Lots, one look per area** (`LOTK`, `lotKind`, `lotApron`, `lotGround`, `drawPadMarks`, `padLights`, `lotProps`,
    `lotLampLit`; Artem, 8 Dec 2026: "parkings lots, make for each area its own parking lot with the textures etc").
    `pd.st` is the area a lot was laid in (`rFeature`; a lot just past the bridge takes the next stage's land), `lotKind`
    that or 3 for a parking area by the bridge. Drawn in the lot's own frame (`lotXf`, `lotAt`, `lotUV`: u along the
    road, v across) with its own numbers (`lotR`, from its s), so every map piece agrees. The bays (`SPOT_U`), the
    circles, the solid parked racers and the physics are as before (a lot's grip is still the concrete's, on the dirt
    too); only the drawing changed. `padLights` gives `[lamps, vending machines, props]`; a lamp's `lk` says how it's
    drawn ('' a post and arm, 'led' the same in cool white, 'toro' / 'drum' / 'bulb' with the props).
    - **Tarmac** (峠): old faded asphalt with square patches of newer asphalt and tar-sealed cracks, oil under the
      bays, heavy rubber round the circles, a concrete kerb, white paint; four sodium lamps, two vending machines,
      stacks of old tyres.
    - **Offroad** (泥): packed earth (the dirt road's), mud round it, ruts through it and round the circles, two
      puddles, grit, logs along its long sides, the bays roped off between stakes; no lamps: two fire drums
      (orange light) and a string of nine bulbs on two poles (moths skip both).
    - **Sakura** (桜): a shrine forecourt: flagstones in rows (`LOTK.stone` 24 px), a raked white-gravel border, a
      granite kerb, the bays and circles inlaid in dark granite, petals (`LOTK.petals` 220, more against the edge);
      four stone lanterns (tōrō) for lamps, a red parasol over a red bench.
    - **The bridge's parking area** (橋): smooth dark asphalt, the bays boxed and numbered 1–4, a big P, an arrow the
      way through, a green walkway along the far side; four cool white LED lamps, a row of four vending machines
      (white, red, blue, white), two benches.
    About 0.3 ms more per map piece baked (3.7 against 3.4 ms on seed 3).
- **Tunnels** (`TUN`, `tunnelAt`, `tunnelKind`, `cutTunnels`, `drawPortal`, `drawTunnelRoofs`) sit at both ends of
  the bridge. Highway traffic is spawned coming out of the first one and dropped inside the last one, so cars never
  pile up where the road changes. A Y fork can put a short one on your own road (`J.tu`, see **Forks and O's**): `tunnelAt`
  looks at `J.tu` first, `tunnelsNear` lists it (`land` 0: open both ends, portals at both, the roof the road's width
  plus `EDGE` + 40 each side), and `JN.tuns` counts them so the tunnel layers are cut and the fx/hint gates
  (`gen.hwy.length || JN.tuns`) run off the bridge too.
- **Side tracks** (`SPUR`, `BAY`, `spurGap`, `onSpur`; Artem, 5 Dec 2026, "a little road to the side where will be dark
  and u can hide there… also make rare shortcuts in the map like in the old nfs"). Laid into the map as the road is made
  (decided once the road still to come can't reach them, clear of every other road, lot and track, only on ground not
  baked yet, so every piece of the map agrees), with no lamps along them:
  - **hide**: a narrow dark track (`SPUR.hw` 22) off either side of a mountain road, about 540–660 px long, out `SPUR.out`
    px into the trees and back on (one every 1,900–3,000 px).
  - **cut**, rare: a shortcut across the inside of a big bend (`cutMin`–`cutMax` px, at least `cutK` × shorter than the
    road round; one each `cutGap` 5,200 px at most).
  - **bay**: on the bridge, a dark emergency bay off the left shoulder (`BAY`; the deck's lamps off near it).
  - **gas**: a gas station, a lane off the road through a forecourt and back (8 Dec 2026; see **Fuel and gas
    stations**). It's lit, unlike the others.
  - The rail is open where a track joins (`gaps`); the ground's bake draws them in.
- **Forks and O's** (`JN`, `JNK`, `jnTry`, `jnEligible`, `jnAt`; Artem, 7 Dec 2026: "a road that can split into 2
  different roads, with !!PERFECT!! cut… a "O" road that will pass the road from top meanwhile theres a road on the bottom
  u already passed… with shadows"; then, after playing it, v2 the same day: "make forks more often, like every minute…
  make splits in the offroad, make continues in the splits, make the AI also drive to the splits, make the "O" can be in
  defferent sizes… add red light and green light for the splits"). Laid by the generator as features of their own
  (`rFeature` → `jnTry` → `tryFeature`, rolled back if anything clashes): forks on Tarmac, Sakura and Offroad
  (`stageType` 0, 2, 1), O's on Tarmac and Sakura; never on the first stage, within `stage0` px of a stage's start, within
  `after` px past a lot or too near the next (`room`; the lot after moves on up to `push` px), or within `apart` of the
  last. `JN.acc` counts the px laid where they may go (all but the bridge): a fork every `forkGap` 800–1,300 of them
  (`forkFirst` 600 the first; v2 was 1,800–3,000), an O every `loopGap` 7,000–9,000 (`loopFirst`). An O that's due but
  won't fit no longer holds the forks back (`jnTry` goes on to a fork). `apart` 600, `stage0` 400, `after` 350, `room`
  300, `push` 2,500 (v3, 8 Dec 2026: "we need more splits"). On the roads tried (`gen.js`, 4 × 120,000 px): 31 forks
  and 11 O's, a fork every ~45 s of driving (v2: 61 s), an O every ~126 s; lots are what keep it from more (`JN.why`
  `lot` 75 of 108 refusals). `JN.list` holds them in s order (`jnTrim` drops the ones behind; a
  circuit sets them aside, `jnSave`/`jnClear`/`jnRestore`). `JN.off` lays none (tests: the old road). `JN.n` counts each
  kind and size laid, `JN.why` why one wasn't. Nothing else is put on one (`jnAt`): cameras, torii, side tracks,
  roadblocks, animals, puddles.
  - **The O** (`rLoop`, `jnCross`): in on a bend of `R1` turning π/4, a leg, round the loop, a leg, out on a bend of `R1`:
    the legs cross at right angles and the later pass goes over the earlier on a bridge (`iU`/`sU` the upper pass at the
    crossing, `iL`/`sL` the lower; `Z`: near the crossing the two may be nearer than `MIN_SEP`). **Sizes** (`JNK.loopCls`,
    picked by weight `w`, `J.cls`; one that won't fit is kept and tried again (`JN.cls`, `JN.loopAt`) and after `loopWait`
    px a smaller one is tried): `small` (a tiny rounded square: `R` 150–170 with straights `L` 60–100 between three
    quarter turns), `mid` (a circle, `R` 225–290), `big` (`R` 330–420) and `long` (a rounded square, `R` 200–250 with
    straights `L` 360–720: the road wanders off, round and back over itself). A plain circle crosses only ~40–64 px from
    the end of its arc (the bends are eased), a rounded square at about `R` + `L` along its legs (`leg` each class's
    straight). The bridge is `Ld` px each way along the upper pass, at its full height `H` (44 px) within `Lf`, easing
    down to the road at its joints (`jnDeckH`). Baked: its span of the upper pass left out of the road's own layers
    (`jnCutRuns`) and drawn over the ground once the trees are in (`jnDrawDeck`: the slab's edge, the slab, asphalt and
    paint running on from the road's, concrete parapets, a joint at each end, lamps `jnDeckLamps`); nothing of the road
    under it shows through (`jnInDeck`). Levels: `jnLv(s)` is 1 on the upper pass near the crossing; with a bridge on the
    screen `render` draws twice (`DLV` 0: the road under it, the cars and everything on it; then the bridge's shadows,
    `jnDrawOver` (`JND.shade`: three soft shadows toward the moon and the dark under its sides) and the bridge itself again
    from the baked chunks over what's under it; then `DLV` 1). Cars only meet cars on their own level (`collideCars`'s
    `_lv`, your car's `jnLvCar`); police don't see you from the other level; skids, sparks and kicked-up bits are drawn on
    the level they were made on.
  - **The bridge, made more of** (`BR`, `BRK`, `brUpdate`, `brItems`, `brDrawLow`, `brDrawHigh`, `drawBrWind`,
    `LAN_GLOW`; his pick: "Cinematic + decor"). Your car coming up onto it (`BR.k`, from how near its road s is to `sU`,
    over `reach` 560 px, eased): the camera pulls out by up to `zK` (12%; `updateCamera`, not during a close-up; `offScreen`'s margins grow with it) and wind
    streaks blow across the picture (`BR.st`, `n` 34 at most, still in the world so at speed they stream past; their own
    random numbers `brR`, so the game's stay the same). On every bridge (`brItems`, worked out once, `J.br2`): paper
    lanterns (red; pink in the sakura) every `lanStep` points on a rope along both parapets, swaying, each glowing and a warm
    pool on the deck under the cars (`brDrawLow`, after `jnDrawOver`); a nobori flag at each corner fluttering downwind;
    a cloth banner across the middle (峠, 桜 in the sakura) over the cars, its shadow on the deck. `brDrawHigh` runs after
    both levels, so they're over everything; the wind after `drawFxHigh`.
  - **Forks: two kinds** (his pick: "both kinds, mixed"; `JNK.eyeP` 0.5 an eye, else a Y, the other tried if one won't
    fit). Each fork has **ends** (`J.ends`): a Y one (F, the split), an eye two (F and M, where it joins again). An end
    `E` = `{ J, at: 'F'|'M', iJ/sJ (the single road's point), ro (+1 F, -1 M: the way out into the fork along your road),
    b0/bd (the branch's end index and its way out), V/Va/N (the lines', asphalt's and rails' meeting points), vi/vai/ni
    (indices out from the end, [road, branch]), jV/jN/jZ, kV/kN, sV/sN/sZ, kE (where its lines end), lt (its lights),
    geo, sig }` (`jnEnd`, `polyX` on offset polylines walked outward). The branch's side `J.sd` (1 right) is the same at
    both ends. `jnEndAt(s, m)` is the end whose stretch s is in (F: from m before F to past its nose; M: from before its
    nose to m past M), `jnForkAt` its fork.
    - **Y** (`rFork`, `J.type` `'y'`): your road runs in straight (`jnLead`: its heading within `h0` of up first), then
      splits; which leg is yours is random (`swap` 0.5: the gentle one, `Rm`/`am`, or the sharp one, `Rb`/`ab`), so the
      AI drives off down the side road half the time. The branch runs on `bl` (`bl2` when it winds), then **winds**
      (`brWind`: `wind` 2–3 bends, `R` `Rw` 380–680 by `dw` 0.25–0.55 rad, straights `Lw` 90–240, its heading off up kept
      within `yMin`–`yMax`) and runs `yL2` + `tun` into the hill: its tunnel's mouth `iP`. **Your road through a tunnel**
      (`thruP` 0.5; Artem, 8 Dec 2026: "make the AI will choose between the splits 50/50", since the AI never went into
      the branch's tunnel): `thruIn` 140–240 px past the split your road goes into a tunnel `thruL` 380–520 px long
      (`J.tu = [s in, s out]`, 384–504 measured), straight, and comes out on its own way; so either the branch or your
      road is the one into the hill. Rolled back if the tunnel would start within 90 px of the nose (`gen.jnBad`
      'tunnel'). Branches 1,776–2,776 px; 7 of 18 Y's went through a tunnel on the roads tried.
    - **Eye** (`rEye`, `'eye'`, `J.sM`, `J.iM`): it splits and joins again ~2,200–2,900 px on (`eyeLen2` 1,000–2,700
      for the legs). Each leg is a **plan** (`legPlan(r, kind)`: a list of `[R, heading to turn to, straight L | null]`;
      v3, 8 Dec 2026: "more interesting roads in the splits not just straight line or just 1 curve"), one kind per leg
      picked by weight (`legW`, `legPick`): `flat` (straight), `bow` (out, back across, back on: the v2 bow), `twin` (out,
      a dip in, out again, back) or `wide` (out, out further, back on a slant). The one straight per plan marked null is
      worked out (`legSolve`) so the leg comes back onto the line it left; `legTrace` runs a plan on a scratch builder and
      `legRun` lays it (`brCurve`/`brStraight` for the branch, `rCurve`/`rStraight` for yours, the shorter padded on along
      the line). Up to `legTries` 8 pairs are tried: the legs at least `eyeMin` 200 apart over the middle `eyeMid` 60% and
      `eyeSep` 260 at the widest, else `gen.jnBad` 'legs'. `J.shape` is `yours/branch`, e.g. `bow/twin`. The branch's
      last 40 points are eased onto your road's point at M ('meet' if they were more than 10 px out), then 240 px
      straight. No tunnel (`iP` is Infinity).
    - Both: the branch (`J.br.pts`, a polyline of its own with the road's fields, s carrying on from F; `brNew`, `brPt`,
      `brStep`/`brStraight`/`brCurve`, `brDone`) is the road's full width and starts on the road's own point, so its edge
      on the outside runs on from the road's with no seam. On the dirt (`brNew`: `dirt`) it's a dirt road like yours.
      Checked (`brClear`) clear of the road before it, the road after it (an eye: past M only, but its mouth), the other
      branches (`BG`: `bgAdd`, `bgNear`, `bgRebuild`) and ground already baked; later road keeps `yHide` px more off a Y's
      tunnel (`clashes`). The road's points carry `jo` (that side's edge open into the branch) and `jx` (no lamps, leaves
      or reflectors on that side) near each end; the branch's `jo`, `jx` and `nc` (no middle line between an end and its
      V). `offRoad` is false on a branch (`brOn`), side tracks keep off it (`spurClear`'s `branch`), `brNear(J, x, y, k)`
      is the branch point nearest (x, y) and how far across it is (`BRI`).
  - **A fork baked** (`jnForksNear`, `jnEndGeo(E)` (worked out once, `E.geo`), `JNF`, `jnPoly`): each layer of both roads
    is one path, one fill or stroke (the runs carry their own points, `runsB`: `[i0, i1, pts, hash, J]`; `pathRunsM`'s
    `more` adds the fork's own lines to the same stroke), so nothing shows twice where they overlap. At each end: the
    white lines inside run on from the V along both (`jnVee`; none on the dirt), a gore between them (`jnGore`: paved, or
    earth on the dirt) with zebra chevrons pointing back at the V (`jnZebra`, `JNK.zebra` px apart), the stop lines (the
    branch's lane in by its V, and your road's two, `jnStops`); the rails inside meet in one rounded end round the nose
    (`jnRails`: steel, red lacquer in the sakura, wood on the dirt, `jnMat`), on a concrete tip with a yellow-and-black
    cushion (`jnNose`); the island beyond is gravel and trees (none on the nose or its lamp); a lamp on the island lights
    the split (`G.lamp`; none on the dirt). A Y's lamps stop `lampOff` px before its tunnel; its mouth is drawn with the tunnels'
    (`jnPortals`, `drawPortal`) and `drawTunnelRoofs` covers what's gone in (cars included). The dirt road's bake
    (`dirtRuns`, `drawDirtRoad`) takes the branch's points as well.
  - **Your car at a fork** (`jnWall` in `collideCar`, per end through `jnEndAt`): in the split's mouth the wall on the
    branch's side is the branch's far one (it's one road there); the nose has a cushion (`JNF.cush`); past it, on your
    road's side of the island its rail is your road's own wall (whichever rail the car is nearer: a slide into it is only
    a scrape), and on the branch's side it's on the branch (its walls) and lost: after `JNK.lost` (0.35) s it's put back
    on your road (`stuckReset`, "Back on the road", `JN.lost`); the branch point last nearest is kept per end (`c.jnJ` is the
    end, `c.jnK`), as an eye's two are 1,000+ px apart. The same for the racer. The AI plans along your road, so
    it never means to go up a branch (which leg is "your road" is random, see above). Slipstream never takes a car up a
    branch (or on an O's other level) as its lead; `raceTouch` only counts a touch on the same level.
  - **Traffic at a fork** (`tc.fk`, `tc.bk`, `jnOnBr`, `jnAim`, `jnEndTo`, `jnSpawn`, `jnTraffic`; `JNK.take`, `spawn`,
    `max`, `look`, `seed`): a car going up decides once, 140–450 px before F, to take the branch (`take` 0.4), and on an
    eye a car coming down does the same before M; indicating. On a Y one comes out of the tunnel every `spawn` 3–6.5 s (at
    most `max` 3 on a branch; none once you're 200 px past the split); `seed` 2 are put on a branch when it comes in range. On the branch it steers for a point on
    the branch's lane (`jnAim`), keeps to the branch's bends and the car ahead on it (by `bk`); its place is still read
    off your road (s, lat), found from scratch each frame (`trafficRoadPos`: `nearestGrid`, since a branch can run far off
    and back), so your driver sees it as a car out to the side. In a split's mouth a car on a branch and one not judge
    each other by where they really are (ahead along its heading, across it), not by your road's s and lat. Into a Y's
    tunnel (`bk` ≥ `iP` + 4): gone; off at the far end (down past F, up past an eye's M): an ordinary car again.
    `jnEndTo(tc)` is the end it's heading for. Not during a race or Empty Road (`raceCalm`), nor with `TEST.noTraffic`. A
    car reused (`spawnTraffic`, `btySpawn`) or the world swapped for a circuit (`trkClearWorld`) drops its fork.
  - **Traffic lights** (`JNL`, `jnPh`, `jnCalled`, `jnLights`, `jnBusy`, `jnTurning`, `jnObey`; his pick: "ONLY for the
    traffic. the AI dont care about the light"). Each end has three: your road's way in (`in`: cars going `ro`, their
    line `stopIn` 30 px out from the end), your road's way back out of the fork's stretch (`leg`: cars going -`ro`, `stopLeg`
    16 px past the V) and the branch's way out (`br`: its line by its V). Your road green (`G`) till a car's coming to the
    branch's line (`jnCalled`, within `call` px) and `Gmin` 7 s are up, then amber `Y` 2 s, all red `R` 1 s, the branch
    green `gMin`–`gMax` 4–8 s (kept on while cars come), amber, all red, back. Beyond `far` (6,000 px) an end rests on
    green (an eye's far end, ~2,600 px on, keeps cycling: cars wait there too). A car stops at its red, and at amber if it
    can stop easily (brakes at most `amb` px/s²; `tc.redStop`). On its green a car out of the branch still waits for you,
    the police and anything moving through the box (`jnBusy` 'join'), but not for cars going the other way in their own
    lane when it comes out on its own side without crossing it (`J.sd !== ro`: a right-hand branch at a rejoin, a
    left-hand one at a split; it waited ~35 s for them before); one going off across the other lane waits at the
    split for a gap (`jnBusy` 'turn', `tc.clr`, `tc.waitT`; still when the light leaves green with it past its line, and not
    for cars stood at their red, `tc.redStop`; coming out it has its own flag, `tc.jclr`, the end it's cleared to join at), and cars coming back out on that lane stop at their line for
    one already turning (`jnTurning`). The police, the wanted car, your car and the racer's go by them all. Drawn every
    frame (`jnSigs` (`E.sig`), `jnDrawLights`, `JNS`, `SIG_GLOW`): a pole on the verge (wood on the dirt), an arm over
    the lane, a Japanese three-lamp head across it (blue-green, amber, red from the driver's left), the lit one glowing,
    and its colour on the road before the line (the low pass, under the cars). **None on the dirt** (Artem, 8 Dec 2026:
    "in the offroad theres shouldnt be lights"): a dirt fork's ends have `E.nolt` (`jnForkAdd`): `jnPh` always says
    green, `jnLights` rests them, nothing's drawn; a give-way junction, the cars' own `jnBusy` checks still apply.
- **Rendering.**
  - The ground is baked in chunks at night (`bakeNightJob`, `BAKEQ`/`pumpBakes`, light maps, street lamps from
    `NIGHT`). No street lamps on the dirt (`lampsIn` skips points with `dirt` > 0.3; 8 Dec 2026), nor a fork's island
    lamp there: the offroad is lit by your headlights, the fireflies and a lot's own lights (those are kept).
  - Other layers: puddles with the moon (`PUD`), the sakura canopy (`SAK`), buildings (`BLD`), torii (`TORII`), trees.
  - The bridge has the deck (`DECK`), the sea far below (`SEA`, `SEAV`, with ships), the city across the bay
    (`CITY`), towers (`TWR`) and decorative oncoming traffic on the other carriageway (`ONC`, 14 cars).
  - `TIERS` / `QUALITY` lower the canvas resolution when the frame rate drops.

### The car and the driver

- **Physics** (`PH`, `drive(h)` at `PH.hz` substeps).
  - The car is a rigid body on four tyres with a Pacejka-like grip curve (`PH.B`, `PH.C`), engine `power` and air
    `drag`.
  - On the bridge, `HWY.pow` (1.4), `HWY.drag` (0.35) and `HWY.aD` (2.5) give a "long top gear". That lets the car
    carry about 170–200 km/h through a slide; without it a drift tops out near 115 km/h.
  - The skills (see **Skills**) scale `PH.power` and `TUNE.top` (the cruise speed in `speedTarget`) while they burn
    (`applyTune`, from `SKP`), and some reach further in: grip (`PH.mu` in `planDrive`), bend speed and braking
    (`SKP.lat`, `SKP.dec` in `speedTarget`, `glH` too), air (`HDR` in `drive`), a direct push (`SKP.push` in `drive`),
    the slide angle (`SKP.slipK` in `planDrive`), the line and the walls (`SKP.edge`, `SKX.cutL/cutR` in `pathRate`,
    `planDrive`, `aiDrive` and `collideCar`; `SKP.glide` in `collideCar`). Bullet Time splits `update`'s time in two:
    `dt` for your car, the driver and the camera, `dw` (`dt × BT.k`) for the world, and `btSee` shows the planner the
    traffic's real (slowed) speed. All gated by `!LAB.ghost`, so the racer's car and the lab's ghosts drive without them. `TUNEK.hwy` is 1 now (the
    old nitro was damped to a quarter on the bridge).
- **Controller** (`PCTL`, `bestControls`).
  - `speedTarget` plans the speed: bends, braking, and the end of the bridge coming up. On the bridge, `glH` limits it
    to a bend speed the swim can hold.
  - `slipTarget` sets the angle and `pathRate` the line.
  - `manjiRate` is the "manji" swing used for swimming.
  - Driver tuning lives in `DRIFT`, `AI_K`, `ALWAYS` (drift 24/7) and `ASSIST`. `ORBIT` does donuts round a lot's
    circle.
- **Traffic on mountain roads** (`trafficPlan`, `AVOID`, `DODGE`).
  - Each car is an encounter (`enc`: `tIn`, `tOut`, `kind` 1 going your way, -1 coming, 0 standing). `DODGE.lo/hi` is
    the gap the car aims for; with no safe gap it follows (`DODGE.follow`, `followCap`), and `DODGE.why` says why
    (`onc` a car coming, `stand`, `room`).
  - **Both lanes are the AI's** (Artem, 4 Dec 2026). A car coming the other way only counts when it's close: within
    `AVOID.oncT` (2 s), or within `oncD` (420 px) plus 0.9 s of your speed, or when it would meet you while you're out
    passing (the pass's time from `passA`, plus `oncPad`). Once it counts it keeps counting for 1.2 s (`tc.oncSeen`),
    so one braking for you doesn't flicker in and out of the plan.
  - **Calm** (`AI.calm`: less angle and pace, the `SAFE` envelope, no manji) comes on only for a car right by you
    (`closeCar`: `AVOID.close` 230 px ahead, more at speed, or alongside). The lab's blend (`labBlend`, `LAB.calm`) uses
    the same rule. On the bridge, and for highway cars, the old rule stays: any car within about 1,200 px.
  - **Up the middle** (`SPLIT`, `splitGap`, `tc.squeezeT`; Artem, 4 Dec 2026: "sometimes see the opportunity to drive
    like in the line itself if theres a traffic in ur line and the opposite line too"). A car going your way close ahead
    (or two, `nSame`), one or two coming (`nOnc`), and no room to pass the usual way: instead of following, now and then
    (`SPLIT.p` 0.7, one roll per car coming, `tc.splitRoll`) the AI threads between them along the centre line,
    straightened up (`slipK` 0.15; planned at `ang` 0.08 with `m` 3 px each side), while they move to their edges
    (`squeezeT`, `edge` 4 px in from the asphalt's edge, briskly, at `slow` 0.8 of their pace; the one coming flashes
    its lights). Taken only with at least `tMin` (0.9 s) before meeting the one coming (`tLate` 0.55 s if it's already
    moving over); if that one still isn't over `tSure` (0.45 s) before, it's called off and the car follows. Not on a
    road too narrow for three (`narrow`), with a police car about, or a car standing in the middle. Yours only (not the
    racer's or the lab's). `DODGE.split`, `STATS.splits`; `SPLIT.no` counts why not (for tests); a hit during one is
    marked `S` in `TEST.hitLog`'s `dodge`. `split.js` on 12 roads × 70 s (at `p` 0.5): 11–13 splits, none hit; about
    300 px/s against 287 without, following 7–10% of the time against 11.5%; car hits elsewhere 0–3 against 2 (small
    bumps, noise). `splitcase.js` staged, three runs: 56 splits in 54 tries, 1 car hit (first run, not traced; 0 in the 36
    tries since), past the slow car in 3.4 s against 5.6–7.2 s (7 of 18 not past in 10 s without). Room left between the two when all three are side by side: 75–105 px
    centre to centre, so about 5–8 px each side of your car: it straightens right up for it.
- **Swimming on the highway** (`hwyPlan`).
  - `swimSearch` is a time-and-lane search over `SWG.K` steps (about 4.5 s).
    - It predicts every car along its own path (`pathLat`).
    - It tries the speed plans in `SWG.pv` in order: go, hold, then ease off. It takes the first plan that gets through
      cleanly and steers for the lane that plan is in a moment later.
    - The car gets a wider berth the faster it goes (`wV`, `wK`). The outer lanes count for a little less at speed
      (`cOuter`).
  - `DODGE.lo/hi` is the gap between the cars beside it right now. `followCap` brakes for the car ahead in good time.
  - `SWIM` sets the swing: it gets flatter and gentler at speed (`angHi`, `aMHi`, `vHi`), with a lead time that grows
    with the slide angle (`lead`, `leadK`) and room kept from the walls (`wall`).
  - `SWS` is the plan currently in force.
- **AI lab** (`LAB`, `GENES`, `SHIPPED`).
  - It tunes the driver's numbers genetically while you watch.
  - `SHIPPED` is the brain every player gets: since 4 Dec 2026 **`lab-v35`**, trained in the game's own lab on Artem's
    phone for 4,747 generations (before it, `cloud-1`: 300 generations in the cloud). `PRO` is the old hand-tuned v1.
    It replaces a player's brain once (`LAB.shipped`), unless theirs has trained longer (`LAB.gen` ≥ `SHIPPED.gen`);
    the "AI upgraded" banner says `SHIPPED.news`.
  - **How the training reaches every player:** the lab's share button (`shareBrain`) gives a code like
    `CANYON-BRAIN v35 g4747 98627.90901…` (14 genes × 1e5). Artem pastes it to Claude; Claude races it against the
    current `SHIPPED` with `tests/live/brainab.js` (same seeds and random numbers, traffic and police) and, if it's as
    clean and at least as good, makes it the new `SHIPPED` (a new `id`, `gen`, `ver`, `news`, the code first in
    `seeds`). v35 against cloud-1 on 16 roads: 382 against 379 px/s, drift 51% against 46%, 1 against 4 car hits, 2 wall hits each (no big one against 1),
    3,637 against 2,753 points a minute (second 8 roads).

### Traffic and police

- **Traffic** (`TRAF`, `TRAFH`, `SOLID`).
  - On the mountain roads: `TRAF`, with IDM car-following (`A`, `B`, `s0`, `T`), cars both ways and indicators for lane
    changes.
  - On the highway (`TRAFH`): 16 cars, lanes 0–3 at 290 / 325 / 360 / 395 px/s (×0.27 = km/h).
    - `spawnHwy` spawns them past the top of the screen.
    - They won't change lanes into you, and a knock pushes them only gently.
  - Traffic and police are solid to each other.
- **Traffic driving styles** (`TSTY`, `trafStyle`). Each car gets one when it turns up:
  - `steady` (half of them), `quick` (faster, keeps a short gap, changes lanes often, flashes slow cars, speeds up when
    honked), `slow` (slower, hogs the middle of a mountain road) and `jumpy` (wanders in its
    lane and taps the brakes for nothing).
  - Per style: pace `k`, gap `T` (passed to `idm`), lane changes `lc`, honks ignored `deaf`, `go`, `weave`, `tap`, `mid`.
  - All styles answer the first honk now (`deaf: 0`). A slow car that ignored it (or only braked) caused rear-ends on the
    bridge.
- **Meeting head-on** (`tc.meetT`, in `updateTraffic`; 4 Dec 2026). Two mountain-road cars coming at each other on one
  line (mostly `slow` cars hogging the middle: `mid` 0.55 puts them only ~31 px apart on a narrow road) used to brake to
  a stop nose to nose and stay there, and everyone behind piled up (Artem's screenshot). Now a car with one coming the
  other way near its line keeps to its own side for 0.8 s (to the edge, at 0.75 of its pace), and two already nose to
  nose and moving apart creep by at 35 px/s instead of waiting. `pileup.js` on 10 roads: 11 pile-ups → 1, your hits
  12 → 4; `headon.js` with slow cars: 4 stuck → 0.
- **Keeping to the asphalt** (`keepOnRoad`, `rivalEdge`). Traffic and police that run (or get knocked) wide are eased
  back onto the asphalt (`hw`), never onto the verge; in lots and the bridge's parking area they go where their bay is.
  Police pull over to the edge of the asphalt, not the verge. The racer's car has `rivalEdge`: past the edge its slide
  outward is caught (`TEST.noRivalEdge` switches it off). Your own car still uses the shoulder when drifting.
- **The free lane** (`TRAFH.free`, `prev`, `freeGap`, `reach`, `freeLaneShift`, `hwyRoom`). On the bridge one lane of
  the four is kept clear ahead of you: nothing spawns in it, nothing changes into it, and a car in it moves to the lane
  beside it when there's room. Each time you pass a car it moves over one lane (no sooner than 4.5 s after the last
  move), to the side with fewer cars. `TRAFH.free = -1` turns it off (for tests).
- **The horn** (`HORN`, `hornUpdate`, `trafHonked`, `hornSound`, `drawHorn`). Held up behind a car for 0.8 s (in your
  path, not much slower than you), your car beeps: "beep beep" by its nose and two short tones (WebAudio, made in code,
  started on the first touch; it's the game's only sound). At most 3 honks per car, 4 s apart. The car reacts by style:
  on the highway it moves over a lane (never into the free lane) or speeds up; on a mountain road it pulls over to the
  edge and slows (`giveT`), or speeds up (`boostT`). The AI's plans see where cars are heading, so it goes by.
- **Police** (`COP`).
  - Speed cameras trigger over 60 km/h, plus traps and chases.
  - Five stars, a bust/escape bar and a verdict seal: 逮捕 (busted) or 逃走 (got away).
  - **When a chase ends** (`copEnd`, `c.quit` 'bust'/'escape'/…): each patrol car drives on in its lane at a traffic
    pace (`c.qv`, a random one between `TRAF.vMin` and `vMax`: `copOnPace`), lights off, till it's out of sight and
    dropped (Artem, 8 Dec 2026: "the police cars just stop mid road, make them just drive on on normal traffic speed
    instead"). On the bridge it goes to the middle of the slow lane (0, or 1 if 0 is the free lane: `copQuitLane`,
    `copOnLat`) at that lane's pace (`laneLat` put it between lanes 2 and 3, holding up both, and the swim doesn't plan
    round police). After a bust they hold 0.6 s first, and a head-on one (`'oncoming'`) holds while you're held
    (`COP.pullT`), since the officers got out of it. A parked one in the dark just goes.
  - Being busted costs a fine; escaping pays a bonus. In traffic on the bridge they lose sight of you sooner
    (`COP.sightH`).
  - On dirt (`COPD`) they have the dirt's grip too: less top speed, softer in bends, weaker brakes and pull, slower
    steering, a shimmy, and a slide drawn into the bend (`c.slide`) with dust off the wheels.
- **The police, harder** (Artem, 5 Dec 2026: "add helicopter sometimes, backups, огрождения, шипы… when u lost the cops
  u will have the system like in the nfsmw05 hide system u will need to find the dark road to the side and hide there if
  theres no helicopter. more stars more hide time"). In every chase, career or Police chase run:
  - **Cooldown** (`COOL`, `coolStart`, `coolTick`, `COP.mode` `'cool'`, `COP.cd`). The escape bar full while they'd seen
    you no longer ends it: "Lost them: going to hide", and they're out looking (one more down the road every
    `searchT` s, searching at `search` of their pace, the oncoming ones in their own lane). Hidden (`sdHidden`: stood on
    a dark track, or most of the way in) the heat goes down in `COOL.t[stars]` s (8 at ★1 up to 26 at ★5); on the road
    at `road` (0.3) of that rate. Hidden, they only see you within `see` (70 px). Seen again: the chase is back
    ("Spotted!"). They give up after `give` (90) s whatever. The police corner's bar shows the heat going down (from
    empty again), its line "Searching for you", "Hiding spot N m", "Pulling in to hide", "Hidden in the dark" (all
    under the corner's 133 u; "Pull over!" still comes first in a chase, then "Helicopter on you").
  - **Backup** (`COPX.back`, `backN`, `max`): from ★2, every 30…17 s two more cars, up to 6 on you.
  - **Roadblocks** (`rbPlace`, `rbSpot`, `rbItem`, `rbUpdate`, `drawBlocks`, `RBL`): from ★3, mountain roads only (not
    the bridge, a tunnel, a lot or a side track's mouth), on a straight-ish stretch out of sight ahead. Everything sits
    on the asphalt, `COPX.edge` (3 px) in from its edge, never on the verge (Artem, 5 Dec 2026: "placed bad and go off the
    map"); a barrier wider than `barW` is tilted less. A patrol car at one edge (`copS` 120 px back). Without spikes:
    barriers right across but for a gap away from the patrol car (`gapK` 0.55 of the road, `gap` 64–84 px), and the
    driver straightens right up for the gap (`RBK`). From ★4 (`spikeFrom`) with spikes: the gap is by the patrol car
    with a strip in it, and one barrier across the rest is marked `ram` (`ob.ram`): the driver doesn't plan round it
    (`planCars` leaves it out), so it goes through the barrier ("Spike strip in the gap: ramming the barrier", said at
    `RBK.say` 420 px) rather than over the strip. A barrier clipped is knocked flying ("Smashed through!", speed ×0.82).
    The traffic is cleared off it and stops short of it. From ★4 a lone strip across one side and past the middle now
    and then (`COPX.lone`): the driver sees it from `RBK.see` (800 px) and goes round it. `roadblock.js` (★4): 5 of 5
    rammed, none spiked; lone strips: 4 of 5 round (1 spiked with a car coming in the only free half, traffic luck: the
    same road dodged it in the next run). Gemini's art (`IMG.cop_bar`, `cop_spikes`): the barrier
    picture is seen from its front (lamps on top, legs under), so only its striped board (`COPA.board`, rows 23–60% of
    it) is drawn, at the code board's 8.4 px across, on the code's trestles with the code's two blinking amber lamps
    (`COPA.lampX`); the strip is drawn as it is. Their shadows are flat black cut-outs (`flatSil`, `COPSH`).
  - **Shredded tyres** (`PUNC`, `PUNCK`): over a strip, 10 s of less power, top speed and grip (eased out), sparks and a
    shimmy ("Tyres shredded!"). Ghost goes over strips and through barriers untouched. A patrol car over a strip limps
    at half speed for 8 s; one into a barrier knocks it flying.
  - **Helicopter** (`HELI`, `HELIK`, `heliStart`, `heliUpdate`, `heliShape`, `heliArt`, `COPA`, `drawHeli`,
    `drawHeliLight`): from ★3, a roll every 14 s (35/50/65%). Gemini's body and rotor (`IMG.cop_heli`, `cop_rotor`;
    `heliArt`: the body `COPA.len` long, the rotor `COPA.R` across on its hub, spun at `spin` of `HELI.rot` with two
    fainter copies behind for the blur, the light bar and tail strobe glowing in code at `bar`/`strobe` of its length;
    its shadow the same in black), big (`size` 1.9), its searchlight a little behind you. Without the pictures:
    `heliShape`, drawn in code. While it's on you they always see you (not in a tunnel or the Smoke Screen), so no cooldown and no hiding; fuel
    for 28–40 s ("Helicopter refuelling"), then 40 s before it can come back.
  - **Hiding and shortcuts** (`SD`, `SDK`, `spurWatch`, `spurApproach`, `sdStart`, `sdStep`, `sdOut`, `sdThru`, `sdDrop`):
    the car leaves the driver's hands and follows a path, as into a lot's bay. In a cooldown with no helicopter, the next
    hiding place (hide track or bridge bay) is taken: braking for it (`SDK.vIn`, `dec`, `stop`), the tail swung out as it
    turns off, the lights off as it rolls up into the dark (`'in'`, `'hid'`) and the car sinks into the dark with them
    (`HIDEK`, in `drawCar`, by 1 − `PARK.lit`; Artem, 8 Dec 2026: "when the car turn off its lights u can see the car good
    tho"): a pool of shade round it (`pool` 0.72, `r` 78 px), its own sprite inked over in near-black (`ink1`, cached
    per sprite, at `ink` 0.84) and the tail lights out; it comes back as the lights come on (`'out'`); then, chase over (or seen, or the
    helicopter, or `hideMax` 60 s), lights on, wheelspin and back onto the road (`'out'`). Escaped on the way in: on
    through without stopping (`sdThru`). A shortcut is taken now and then (`cutP` 0.4, `cutPC` 0.85 in a chase, rolled
    once each), at speed, sliding through its bends (`'cut'`, "Shortcut through the trees"), and never with a lot before
    `SDK.lotPad` (2,600 px) past where it comes back on, so every lot is still asked about. Not in the lab (`labStart`
    and `labStop` drop it), a race, a lot, the main screen or the away card. The skill row fades out while the car's on
    a side track (it's driven by the path there, so the pace skills would do nothing).
  - **Money:** none of this pays or costs anything new; fines and bonuses are as before (none in a Police chase run).
  - **The driver in a chase** (`CHK`; Artem, 5 Dec 2026: "in chases I feel like the AI need more knowledge at some
    situations"). `busttrace.js` traced 17 busts: 9 stuck behind a slow car with one coming (traffic slows and pulls
    over for a police car coming the other way, and the driver wouldn't go up the middle with a police car about), 3
    nose to nose with a car stood the other way (the stuck clock ran at a quarter, `STUCK.queue`), 3 in tight bends. So
    in a chase: up the middle (`SPLIT`, `splitGap`) is allowed with a police car coming (it keeps to its edge as it
    comes) and always taken (no roll; `CHK.split`); the stuck clock runs at full rate (`CHK.stuck`); a police car
    coming is given `CHK.copM` (14) px more berth in `trafficPlan` (it stops dead if you're in line with it, and the
    driver's margin was exactly its own); a traffic car stood nose to nose with you goes round on the side with room
    (`blockT`, any time, not only in a chase); Again on the road fades the cars within `CHK.again` (320) px. Same 6
    roads, up to 3 busts each, before → after: median time to a bust 104 → 134 s, busts in under 60 s 6 → 0 (shortest
    7 s → 71 s), 2 runs not caught at all. What's left: tight bends (the police are quicker there) and a slow car with
    cars coming both ways.
- **Close-ups** (`CINE`, `CINEK`, `CINET`, `cineOk`, `cineWant`, `cineGo`, `cineUpdate`, `drawCine`, `cineVig`; Artem,
  5 Dec 2026: "zooming in effects sometimes… when the player just start the chasing it will zoom for a sec with effect
  and animation into the first policeman… same about the helicopter or something important"). For a moment the camera
  eases in on it (`cam.z` to `z` 1.8, aimed `aim` 0.7 of the way to it; `cam.z` was always 1 before), the world slowed
  to `slow` 0.4, black bars in top and foot (`bars`), the edges darkened (`vig`), the police's red and blue washing in
  from the sides (the game's own `RED_GLOW`/`BLUE_GLOW`, at `lit`), paper corner brackets on a vermilion shadow
  closing on it and its name stamped beside it through `drawBanner` (a new `yU` argument: its height in u), kept under
  the verdict when one's up and over the chase clock / lots switch line (`askSetLayout().y`). Every one carries the
  chase's seal 追 (関 is the lots' seal, the other kanji racers'); "spike strip" as everywhere else. A close-up about
  to say "Spotted!" takes the place of the pop (`cineFree`). `cineStop` ends any at once (the main screen, the lab). In 0.32 s, held 1.1, out 0.5 (real seconds), at least
  `gap` 6 s apart. When: a chase starts (the first patrol car near and in sight, wanted for up to `lookChase` 40 s, while the chase lasts), the
  helicopter comes in, a roadblock or lone strip in sight up the road (220–640 px, `rb.cine`), found hiding
  ("Spotted!"). Labels in `CINET`. Not in the lab, a race, a lot (or one you said Stop to), with the main screen or a
  card up. `TEST.cine` is off under Playwright, so the older tests keep their timings.
  - **Five looks, a different one each time** (Artem, 6 Dec 2026: "we need some different kind of animations not just 1,
    cuz everytime doing the same animation is like brainrotting"). `CINES` holds each look's camera (`z`, `aim`, `in`,
    `hold`, `out`, `slow`); `cineStyle` takes the next from a shuffled bag (`CINEBAG`), never the same twice running
    (the first not `frame`, the one he'd seen); `CINE.style`, `CINE.p` (= `cineP()`). `drawCine` draws by look:
    - `frame`: the one above (bars, brackets, name beside it).
    - `lines`: a snap in (0.16 s) and a jolt (`cam.shake`), white speed lines rushing at it from every edge, a few
      vermilion (集中線, `cineLines`: `n` 70 wedges, a new set every `flick` 0.07 s, thinning while held); its name at the
      top or the foot, whichever is further from it.
    - `iris`: ink over everything but a circle closing on it (`cineIris`, `cineIrisR`: to `ring` × its size), a
      vermilion brush ring painted round it as it closes, open at the end (円相); its name under the closed circle.
    - `panel`: no zoom: a slanted manga inset slides in on the half away from it (`cinePanel`), a close crop of the
      picture copied before anything's drawn over it (`cinePanelGrab`, kept in `CINEP`; up to `mag` 2.3 ×, less for a big
      one like the helicopter), a tail and a ring to it; its name on the inset's far side from it. The inset goes on the
      half with more room, against its name at the top or the foot (as far from what it shows as can be), and shrinks
      to fit (`cinePanelBox`); its size is decided as it starts (`CINE.pb`), so it holds still and its canvas is made
      once. A close-up's name keeps under the verdict or a stage's banner when one's up.
    - `cuts`: three hard punch-ins (`steps`: the camera there at once through `CINE.snap`, a flash and a jolt each, the
      bars thicker each time, `bars`), then a hard cut back out; its name once the last cut is in, at the top or the
      foot, whichever is further from it.
    `CINE.force` plays one look only (tests); `CINE.styles` counts them.
- **Busted cutscene** (`cineBust`, `BUSTK`, `BCREW`, `BCREWK`, `crewUpdate`, `drawBustCrew`; Artem: "when busted then
  make some cutscene or something"). Being busted: a white flash, the camera closes on your car (`CINEK.bust`: `z` 2.1
  creeping in by `push`, world at 0.8, in 0.45, held 3, out 0.65 s), the car brakes to a stop (`TGT.v` 0 and its speed
  down by e each 1/`stop` s), the patrol cars box it in, and two officers get out of the nearest (`BCREWK`: from at
  most `from` 170 px out), jog up to your doors with torches on the car and stand there; the 逮捕 seal slams down once
  you've stopped (`BUSTK.seal`, `COP.resDel`, a shake), you're held `pull` 3.2 s, and a chase run's card waits `card`
  1.4 s more. Officers are drawn in code top-down (navy, cap, gold badge, a reflective band, a pale rim so they read on
  a dark road, `size` 1.25). It has its own bag of looks (`CINEB`, the hold 3 s in each, for the crew and the seal):
  `frame` (the zoom above), `iris` (the circle closes round your car, the officers walking in out of the dark, `ring`
  3.4) and `lines` (a snap in on your car, the lines thinning out while you're held).

### Money, lots and racers

- **Score and money.**
  - `SCORE` holds the drift chain, combo and pops. `PTS_PER_YEN = 10`.
  - `fmtMoney` writes ¥ amounts, as K/M/B… past a million.
  - `ECON` holds the rate, what's been earned and the away pay; `econSave` saves it.
- **Checkpoints** (`CP`, `CPK`). The steps:
  1. `cpWatch` **asks at every lot** (Artem, 4 Dec 2026: "ask everytime", "even when no races"): "Stop at the lot?" at
     the foot of the screen with **Stop / Continue**, painted straight on the road with no sheet under it (`drawAsk`,
     `ASKUI`, `ASKL`; see-through buttons `askSync`/`AB`; Enter is Stop, Esc is Continue). **The world slows to 0.3**
     while it's up (`SLOW.k`, eased in `update`; the question's own fade and clock run in real time). It comes up about
     `ASK.t` (2 game seconds) before the car would have to start braking (`cpNeed`; beside the bridge, before
     `CPK.look`) and stays `ASK.real` (6 real seconds; the hair under it, `CP.askL`), or less if the car gets too near to
     stop. Only Stop (`cpAnswer`, `CP.ok`) makes the car pull in, even with nobody you can pay (the pick screen says
     "Need ¥X"); a lot with no racers at all is a short stop (`ASK.rest`), then on. A Stop that can't be made says so
     ("No way in: a car in the way", "Too fast to pull in", "Missed the way in"). Continue or no answer and it drives
     on, so with nobody playing the AI keeps drifting. The AI only heads for the lot once you've said Stop
     (`cpStopping()`). The art is the game's own ink strokes for now; Gemini plates are planned to replace them.
     - **Stop always stops** (Artem, 4 Dec 2026: "i click on stop and it doesnt stop and its happens a lot"; it failed
       about 1 time in 3). A car going by the bay (`cpBlocked`, looked for from `CPK.pre` px before the slide): the car
       pulls up `CPK.hold` px past where the slide starts (braking at `CPK.decW`, by hand if the driver is slow about it)
       and waits up to `CPK.waitMax` s (`CP.waitT`), then slides in from where it stands (at least `CPK.vSlow`). Same
       for a car too fast or sideways at the turn-in. Traffic queued behind you is ignored. Once you've said Stop no
       new chase starts (`offence` is off while `cpStopping()` or `CP.state`). With the police already on you there's
       no question (a note, "Police on you: no stop here"; asked if they're gone in time), and a chase that starts
       while it's up closes it. `stoptap.js`: 60 of 60 Stops pulled in, 16 of 16 with you holding.
     - **The switch** (Artem: "a button on bottom right… if the button is on hide then dont ask it and always
       continue"): "Lots: ask" with the 関 seal at the right, over the question's line (`ASKSET`, `ASKSL`,
       `drawAskSet`, `askSetSync`/`ASB`, a `role=switch` button). Tapped it says "Lots: skip" (faint) and no lot is
       asked (`CP.why` `skip`); tapped while the question is up, that lot is passed too. Saved in `canyonDriftAsk`.
       Hidden in the lab, races, lots and the away card.
  2. `cpApproach` slows the car. On the bridge it moves into the lane next to the lot first.
  3. `cpStart` slides the car into a free bay along a curve, waiting a moment if a car is in the way.
  4. The car parks and waits on the racer pick screen.
  5. Race, or `cpGo` / `cpHandBack` to drive on.
  - `CP.why` says why a stop was dropped (`traffic`, `police`, `passed`, `speed`, `declined` for Continue, `noanswer`,
    `skip` with the switch off).
  - No stop while the police are chasing you (no question either).
- **Stuck reset** (`STUCK`, `stuckWatch`, `stuckReset`; Artem, 4 Dec 2026: "if the my/enemy car stuck then reset the
  car like 10 metres after but u wait 2s"). Your car or the racer's that gets less than `STUCK.go` (40 px) up the road
  in `STUCK.t` (2 s) is put back on the asphalt `STUCK.ahead` (133 px = 10 m) on, facing up the road at `STUCK.v`, where
  no car is (it looks further on, 40 px at a time, if one is), with a puff of smoke and "Back on the road". Not while
  it's meant to stand (a lot, waiting to pull in, pulled over, donuts, the away card, a race's start); queued behind
  traffic the clock runs at a quarter. `TEST.noStuck` switches it off; `STUCK.log` lists each reset. `stuck.js`: pinned
  cars reset after 2.0 s, 133–135 px on; 0–3 resets in 6–10 min of plain driving.
- **Racers** (`RIVALS`, `RACE`, `RACEK`).
  - There are 24 made-up racers in 3 classes (`RCLS`). Each has a name, a car name, a kanji seal, paint, rim, wing,
    stats `pow/grip/top/skill` from 1 to 10, and a bet from ¥5,000 up to ¥18M.
  - Each lot offers the next 3 in order (`ECON.rivalN`).
  - A race runs over the next **5 areas**, first to **3** wins, and the winner takes the bet (a win pays 2× the bet).
  - An area goes to **whoever is over its line first** (`RACE.cross`, `raceArea`), not drift points (changed 4 Dec
    2026). The race corner shows who leads and by how many metres (1 px = 7.5 cm).
  - The start: the road is cleared (cars out of sight go, cars in view fade out, parked ones stay parked) and no
    traffic comes until `RACEK.calm` (10 s) after the go. On mountain roads no traffic spawns during a race at all.
  - The racer's bay stays theirs while you race, so no car parks where they were.
  - **The parked racers are solid** (Artem, 6 Dec 2026: "the cars in lots theyre invisible and u can drift on them, not
    good. they needs to be with hitboxes"). Before, they were only drawn. Now each one is a body that never moves
    (`RPARK`, `rparkUpdate`, made each frame for the lots near you, `fixed`, `carIM` 0), the size of a car: your car
    bounces off it (a crash, as any car: `onCarHit`, `RPARK_HIT`), and so do the racer's car, the traffic and the police
    (`collideTraffic`, `collideCars`); the driver plans round them as cars standing there (`planCars`; not in a lot beside
    the bridge's lanes, `plan`); the stuck reset won't drop a car on one. Pulling out of the near bay of a row with a car
    in the far one in front of it (you, or the racer rolling out to a race's start) goes out toward the middle first
    (`bayOut`), so it never drives through that car. `TEST.noRpark` brings back the old see-through ones (for tests).
    **Donuts by them** (`DONUT`, `donutC`, `rparkIn`): the AI's donut swings out to about twice its circle and its first
    swing carries on ~120 px, so with racers parked the circle is tighter (`rIn` 0.72 of 88) and `back` (34 px) further
    from the bays, the car comes in at the tighter circle's own speed, starts only `late` (25) px or more before the
    centre (out to the side at least `side` × r; later and it drives on: no donut), and comes out only heading back to
    the middle (not up the side into the near bay). None in the bridge's parking area with racers parked (they sit
    between it and the lanes). `lotcars.js`: your car rolled at one at 260 px/s stops bumper to bumper (impact 277) and
    glances off; stops in and out beside them and lots driven past: 0 touches; race starts from every bay (`bayOut`): the
    racer's car 59+ px across from a parked one, never through it. `donutlot.js` (donuts staged at lots with racers, 9
    roads): before 6 hits in 10; now 0 in 41 (4 of 45 skipped as late), closest 74 px centre to centre, no wall hits.
  - `rivalPace`: for each of the four stats they beat you on, their car is `RACEK.pace` (3.5%) quicker all round, and
    slower for each you beat them on, so the pick screen's "You're stronger / Close match / They're stronger" holds.
  - **While you race** (Artem, 4 Dec 2026): a stroke up the right edge (`drawRaceGap`, `RGAP`) with you as the white
    tick in the middle and their seal riding up it while they lead (vermilion) or down it while they trail (gold), the
    gap in metres beside it (squeezed toward the ends with `tanh`, `RGAP.m` 75 m); and over their car their seal, first
    name and a vermilion nick pointing at it (`drawRivalTag`), while their car is on the screen, so you can pick it out
    of the traffic. Both fade with the race corner (`raceFade`).
  - The rival is a ghost car driven by the same AI, with its own car and brain. Skill 1 maps to the `PRO` brain and
    skill 10 to `SHIPPED`.
  - Each racer has two pictures of their own car, drawn in stock green with blue rims: the 3/4 view for the pick screen
    and a top view that becomes the in-race sprite. Both are repainted at load (`recolor`, `rivalArt`) from the
    `RIVALS` entry; `wing` adds a spoiler seen from above.
- **Racer pick screen** (`drawPick`, `pickLayout`, `pickSync`, `PICKL`).
  - The ladder: the racers' seals along the top, each with its bet.
  - Their car big, with their seal's character painted huge and faint behind the name.
  - "You're stronger / Close match / They're stronger", worked out from their stats against yours (`myRacer`). Each stat
    is a gold stroke with a white tick where yours is.
  - Each stat row ends in figures: theirs in gold (counting up with their stroke), yours in white, under "them" and
    "you" (`statNum`).
  - "Win ¥X for ¥Y", one big Race button and a quiet "Drive on".
  - See-through DOM buttons (`PB`) handle touch and screen readers.
- **Skills** (`SKILLS`, `SKI`, `SKK`, `SK`, `SKP`, `SKX`, `BT`, `DEC`, `skFire`/`skTap`, `skUpdate`, `slipUpdate`,
  `cutUpdate`, `partUpdate`, `emptyFire`, `smokeUpdate`, `decoyFire`/`decoyUpdate`; Artem, 4 Dec 2026: the player only
  fires skills, 25 planned). 14 in: his first five, and nine he picked from the suggestions ("1 2 3 7 8 10 13 14 17
  with tons of effects and animations and visible all"). Each burns `dur` s then recharges `cd` s (his five's `dur` are
  his; the rest of the numbers are starter numbers, mine). Five in use at a time (`SK_LOAD`, `SKS`; Artem: "its only 5 skills
  out of the whole skills we have"), fired by a tap or a key (`SK_KEYS`: 1–5; N = Nitro). Yours only: not the racers', not the lab. Measured on the same road with and without (`skillab.js`),
  inside one long drive (`skillrun.js`) or by what they do (`skill9.js`). Top row, pace:
  1. **Full Send** (10 s, cd 30): power +60%, top +50%, grip +30%, bends ×1.45, braking ×1.6, never steadied by
     traffic (`SKP.noCalm`). +12% further on the same road (up to +36% on a mountain stretch); in traffic 91 against 78
     km/h, no car hits, a few light wall touches (1 hard in 16 tries): risky, as asked.
  2. **Nitro** (3 s, cd 20): power +90%, top +50% and a push of 420 px/s² while under the wanted speed (power alone
     did nothing much: +0.8%; in a slide the rear tyres spin anyway). +9.7% further in its 3 s. The flame (`NOSFL`,
     `NOS.k`).
  3. **Rocket** (5 s, cd 20): under the wanted speed by 25 px/s, a push of 1,500 px/s² (`SKP.push`); a race start or a
     pull-out from a lot: no wheelspin, launch ×4 (`RACE.memMe.rk`, `CP.rk`). Back to speed after a dead stop in 0.24 s
     against 0.57; off the race line in 0.45 s against 1.2.
  4. **Overdrive** (5 s, cd 35): power +120%, top ×2, a push of 600, grip ×0.85 while the driver plans bends ×1.1 and
     braking ×1.15 as if it had more: it runs wide. +20% further, 4 wall hits (2 big) in 12 tries against 0: very risky,
     as asked. Red screen edges, speed lines, exhaust flames, red afterimages, the camera trembling.
  5. **Slipstream** (10 s, cd 25): a car going your way within 900 px: top +15% to close; in its draft (420 px
     behind, 70 across): air ×0.35, power +45%, top +30%, white air streaks; at 300 px it pulls out to the car's freer
     side, straightened up (`slipK` 0.3: a car sliding sideways is too wide to get by), with the slingshot (power +90%,
     top +30%, on for 1.2 s after you're by); Full Send's bends meanwhile. `slippass.js`: every try slingshots, passes
     ~10% quicker (3.5 s against 4.0), 0 hits. (Lining up right behind the car was tried: the driver's planner keeps a
     sliding car off another's line, so it only braked.)
  6. **Sticky Tyres** (6 s, cd 25): grip ×1.8, bends ×1.8, braking ×1.4, the slide cut to 0.35 of its angle: it grips
     round. +21% further, 0 wall hits. Four glowing orange tyre lines (`SKX.hot`), hot wheels, sparks and rubber.
  7. **Perfect Line** (8 s, cd 25): bends ×1.3 on grip ×1.3 (more bend speed alone only slid it wide: −4%), top +10%;
     a wall only glides you along it (`SKP.glide`: no knock, no speed lost, no crash, a spray of gold). +9% and +19% on
     two sets of roads, 0 wall hits. A gold dashed line runs ahead along the line the driver will take.
  Bottom row, the road, the traffic and the police:
  8. **Shortcut** (8 s, cd 25): the inside wall of a bend moves out (`SKX.cutL/cutR`: up to 90 px, at most 0.3 × the
     bend's radius, none on the bridge, by a tunnel or in a lot; it comes back at 80 px/s); the driver swings over to the
     inside quicker (`swing`) and cuts across through the trees at full speed. Out past the wall on most roads (up to
     ~45 px), +14.5% further, 0 wall hits. Dirt and grass thrown up, the trees shaken.
  9. **Ghost** (3 s, cd 20): through traffic and police (`collideTraffic` skips you; `SKX.inCar`), drawn see-through
     (`SKK.ghost.alpha`, `ga` in `drawCar`); the driver ignores traffic (`SKP.blind`) until the last 0.6 s; still inside
     a car at the end, a ghost up to 1 s more. 0 hits while on.
  10. **Part the Road** (5 s, cd 25): every car within 1,600 px ahead pulls over to its edge and slows (`giveT`, as for
      the horn); on the bridge the cars in your lane and the next move out a lane (`hwyRoom`). Cars go from 0.25–0.6 of
      the half-width to 0.6–0.8 in 1.5 s, 0 hits. Chevrons run up the road, "!" over each car, wind up the edges.
  11. **Empty Road** (15 s, cd 40): the traffic ahead goes (out of sight at once, in view fading in sparkles); none comes
      while it burns (`raceCalm`); after, it comes back a car at a time. A band of light sweeps up the road.
  12. **Bullet Time** (4 s, cd 30): the world runs at 0.35 of your time (`BT.k`): traffic, police, the racer, smoke and
      fireworks; your car, the driver and the camera don't. The world goes grey but for a bubble round your car
      (`SKBT.r`) with a clock's ticks, pale afterimages. 0 hits.
  13. **Smoke Screen** (5 s, cd 25): thick smoke off the back; the police within 1,500 px can't see you (`c.blindT`),
      slow and wander, and don't count toward a bust; escaping fills 0.5 a second more. Escaped in 1.75–3.5 s against
      20 s without. "?" over them.
  14. **Decoy** (8 s, cd 35): a see-through copy of your car splits off to the far side and drives off into the trees
      (on the bridge, off up the lanes), gone in 2.6 s; the police chasing you go after it (`c.lureN`, `decoyLured`),
      then stop where it went; escaping fills 0.35 a second more. Escaped in 2–6.5 s. With Smoke Screen or the decoy
      out, no new chase starts (`offence`).
  - **Effects** (`SKFX`, `skFxUpdate`, `drawSkillFxLow` under the cars, `drawSkillFxHigh` over them, `drawSkillOverlay`
    over the whole picture): rings off the car on every firing (in its colour, `SKCOL`), specks (`skBit`), afterimages
    (`skImage`, a light cut-out of your car from `skSil`), the smoke screen's puffs (`skPuff`), "!" and "?" marks
    (`skMark`), Part's chevrons (`waves`), Empty's sweep. Gemini's effect frames (`IMG.skill_fx`, rows: 0 shockwave, 1
    smoke, 2 gold sparks, 3 cyan shimmer, 4 clock ring) play through `skAnim`/`drawFxFrame` (`SKFX.anims`, 5 frames, the
    two either side blended): a shockwave off the car on every firing; shimmer for Ghost (firing, each car you pass
    through) and the Decoy (split, gone); gold sparks for Perfect Line (firing, gliding on a wall), Sticky Tyres and
    Empty Road (each car going); the smoke screen's puffs are its smoke frames, turning (`SKFXK.smoke`, `dark` off the
    lamps); Bullet Time's clock ring is its clock frames (first ones coming in, last ones going out, `SKFXK.clock`), with
    the code's hand on top. The code-drawn versions stay as the fallback: the skills' sheets are optional (`OPT_ART`:
    `loadImg` gives null for a missing one instead of stopping the game). Gemini's smoke costs more to draw (one frame
    a puff, up to ~90 puffs: about 14 ms a frame in SwiftShader against 10 drawn in code).
  - **The row** (`SKL`, `SK_LOAD`, `SKS`, `skLayout`, `skArt`, `skGlow`, `SKM` (its own cache), `SKC`, `drawSkills`,
    `skSync`/`SKB`, `skKey`; fallback `skTilePath`, `SKDRAW`, `skIcon`): five tiles in a row at the bottom left
    (`SKL.b` up, `SKL.side` in; 33 u, 10 u apart, at 0.8 opacity, `SKL.op`; each tap box the slot's width, 43 × 45 u). How it got
    there (Artem, 4 Dec 2026): two rows of all 14 at 50 u; "smaller and opacity 0.8" (40 u); a screenshot with the left
    edge circled, "only 5 skills": a column of five at the left (44 u); "2 times smaller" (22 u); then "set the buttons
    to its old position and make the button 1.5 of its current size": back at the foot, 33 u; "bottom left side". The five are `SK_LOAD`:
    for now his first five in his order (Full Send, Ghost, Nitro, Slipstream, Rocket); how the five get picked is his
    to say. The other nine are built but not on it. Each one of Gemini's hand-drawn tiles
    (`IMG.skill_art`, red tiles for the pace skills, paper ones for the road, traffic and police), the whole button.
    Each tile's state is put on it in a scratch canvas (`SKC`, `source-atop`), so the shades follow the drawn tile's
    own tilted shape. Ready: as drawn, breathing. Burning: a glow round it in its colour (`SKCOL`), a light pulse, the
    time used shaded in from 12 o'clock (`SKL.used`). Recharging: dimmed (`SKL.dim`), the uncharged part more
    (`SKL.shade`), a gold line where it ends, the seconds in gold. Fired: its name and what it does stamped in over the
    row, from its left end, for 1.5 s (`SKFX.cast`, `SKL.castY`/`sayY`). Without the sheet: black lacquer tiles drawn in code with `SKDRAW`'s icons and rims. Shown
    on the road, on a race's grid and pulling out of a lot (`skShown`); hidden in the lab, on the away card, with the
    lot question up and pulling into or parked at a lot. The lab button moves over it at the left while it shows; the
    "Lots: ask" switch sits at least `ASKSL.bar` over it.
  - **Gemini art for the skills** (4 Dec 2026): `art/gemini/prompts_skills.md` has the first prompts. The tiles in use
    are `art/gemini/skills/tiles_art_v2.jpg` (4 × 4 on green, `SKILLS` order, then Locked and Empty slot, not used
    yet); the effects are `fx_sheet.webp`. `python3 tools/cut_skills.py` cuts them into `assets/skill_art.png` and
    `skill_fx.png` (numpy and Pillow only). Each tile is cut to its own body (`body`: a morphological opening takes off
    the strokes spilling into the gap), fitted, given the pencil grain (`pencil`, `PENCIL`: the paper showing through in
    small holes along diagonal strokes, seeded so it's the same each run) and the sheet is saved in 128 colours (240 KB
    against 1.3 MB). The older sheets (`icons_sheet`, `tiles_sheet`: ink icons on lacquer tiles; `icons_flat_sheet`;
    `tiles_art_v1`) are kept as history; `skill_icons.png` and `skill_tiles.png` are in git history.
- **Shop** (`UPG`, `GARAGE`, `drawShop`, Tune / Garage / Rebirth). The old shop code is there but **switched off**:
  Artem decided "racers only for now". `UPG` keeps only Combo, Shadow and Night shift (still read by the police and the
  away pay); its Engine, Tyres and Style rows were dropped. All three cars are yours.

### Main screen and Police chase (5 Dec 2026)

- **The main screen** (`MENU`, `MENUL`, `menuLayout`, `menuSlab`, `menuBar`, `menuCar`, `menuGlow`, `drawMenu`,
  `menuSync`/`MB`, `menuUpdate`). Artem: "continue the carier mode in the left side… 4 height x 2 width with % of
  complete of it, then on the right side theres 2 modes… with 2x2 size". At launch (`MENU.on`; off under Playwright, so
  the older tests start on the road). **Its look is not the ink HUD's** (Artem, after the first version in ink and
  seals: "no japanes style and black background and not the gameplay as background"): plain black (`MENUL.bg`); with it
  fully up `render` draws nothing of the game (an early return; the game still runs behind it, the AI drifting). The
  name in the HUD's Latin face (Dela, `MENUL.name`, `title` 30) and your cash; then a 4 × 4 grid
  (`MENUL.max` 420 u wide at most, square 2 × 2 tiles), each tile one of **Gemini's photos** (`IMG.menu_career`,
  `menu_chase`, `menu_tune`; Artem's pick, "this", 5 Dec 2026), filling it (cover) with rounded corners `MENUL.r`, and
  dark shades behind the words (`menuPhoto`, built once per size and kept like `menuSlab`; `MENUL.shTop` under the title, `shFade`/`shFoot` to the foot);
  buttons are slanted bars of road paint (`menuBar`, `MENUL.slant`). Titles and buttons in capitals. The photos are
  optional (`OPT_ART`, webp, `WEBP_ART`): without them each tile is drawn in code as before, a slab of the night road
  (`menuSlab`: the game's asphalt, concrete for the garage, a lamp's warm pool) with the game's own cars on it
  (`menuCar`), as described below.
  - **Since 11 Dec 2026 one tile** (one finger: Career, Police chase and Tuning gone, his words): **DRIVE**, the
    grid's whole width and height (`L.gw` × `L.gh`, square), Gemini's career photo (your red car and a white rival on a
    night mountain road; in code without it, your car drifting under the lamp). DRIVE and "Hold anywhere to swing out. Let
    go to come back" at the top; from the foot up: a gold **START** bar the tile's width, "Your best run, N near misses"
    (or "No run yet: how far can you get?"), your best distance in gold, counting up (`CHASE.best1`). A tap (or Enter)
    is `menuPick('career')` → `menuCareer`: the main screen goes and the run starts from the road under it (the old game:
    it drives on). Its button says "Start a run: your best …". `IMG.menu_chase` and `menu_tune` are still in `assets/`,
    unused.
  - **Before 11 Dec 2026** there were three tiles: **Career** (left, tall: the % of racers beaten, their dashes, the
    chapter's boss, CONTINUE, opening the chapter screen), **Police chase** (right top: its photo's light bars flashing,
    your best, START) and **Tuning** (right bottom: "Upgrade your car", TUNE, opening the Tuning screen; locked "SOON"
    from 5 to 8 Dec 2026).
  - **Animations** (Artem, 5 Dec 2026: "animations and effects when clicking on it… animations of the texts, bar etc.
    remove this line under the canyon drift text, make the text animated"; `MENUA` has every timing; the moving parts
    run on `MENU.clk`, so stepped tests see them too). The name's letters drift in one after another from the left,
    leaning and overshooting, a puff of smoke where each pulls up (`drawMenuTitle`, `menuInk`), then a sheen runs across
    them every 3.6 s; the dashed line under it is gone. Your cash counts up. Each tile comes in after the last, its photo
    settling from 8% bigger and then breathing slowly; its words slide in, the % counts up, the racers' dashes paint in
    one after another, the next racer's car rolls in, the bar wipes in (`menuBar`'s `wipe`) and a shine runs across it
    every 3.2 s (`shine`). A finger on a tile insets and darkens its photo and
    dips its bar (`MENU.press`, `MENU.pk`, set by the buttons' pointerdown). A tap: a ring off the finger (`menuRing`),
    a flash, and the tile **stays where it is** (no zoom: Artem, 5 Dec 2026, "dont zoom the picture when click on it"),
    darkening, while the others slide off and the name rises away (`menuPick`, `MENU.go`, 0.55 s), then the main screen
    fades into the road (Enter does the same, the ring off the Continue bar).
  - **Parked under it** (Artem: "when clicked on it start the car not just already driving in the middle, show it like it
    was parked in a parking lot"; `PARKK`, `PARK`, `menuPark`, `parkStart`). Once the main screen covers the road the
    car is put in a free bay of the next lot ahead (its racers in the other bays; the road made far enough on, the ground
    built at once, police cleared, the camera snapped), lights off (`PARK.lit`, `drawCar`'s lamps). It's in the lots' own
    pull-out (`cpGo`, `CP.state` 'leave', `CP.menu`), held while the main screen or the night-shift card is up. Then the
    lights flicker on (0.3 s), the engine catches (0.75 s: puffs out of the back, a shudder), and at 1.25 s it spins its
    wheels and pulls out like from any lot. In a chase run the clock, the police and "Run!" wait till it's out
    (`CHASE.ran`); Again after a bust starts on the road. No lot ahead to be had: it drives on from where it is.
    While the main screen covers the road the ground is baked `PARKK.bake` (8) ms a frame, so nothing blocks. Taps wait
    till the main screen has been up `MENUL.land` (1 s), so the tiles are in before one can be picked; opening it drops a
    lot you'd said Stop to (`cpDrop`), so no bay stays held.
  - The whole tile takes the tap. While it's up: no lot is asked (`cpWatch`), no chase starts (`offence`), the skills,
    the lab button and the "Lots: ask" switch are hidden, and the night-shift card waits for it to close.
  - **The way back:** a small vermilion seal with three lines (`drawMenuSeal`, `MENUL.hx/hy`, 26 u, under the fps
    readout), shown on the road and in a chase run (`menuSealShown`), not in the lab, a race, a lot, a chase in your
    career, or with a card or the lot question up. Esc does the same.
- **Police chase** (no tile since 11 Dec 2026: with one finger `CHASE` is the run, see **One finger**; what follows is
  the old mode, still in the code) (`CHASE`, `chaseStart`, `chaseStop`, `chaseUpdate`, `chaseEscaped`, `chaseBusted`, `copChase`,
  `drawChaseHud`, `drawChaseOver`, `chaseOverLayout`). From the main screen the run starts in the lot you're parked in
  (see above): once you're out, a chase starts (`copChase(1)`, "Run!"); get away and the next starts 3.5 s later with a star more
  (`CHASE.lv`, up to 5); busted ends the run. Your time and escapes ride bottom right ("0:10 0 escapes" by a 追 seal,
  where the "Lots: ask" switch sits, hidden in a run). Busted: the 逮捕 verdict as always, then a card like the night
  shift's (seal 捕, "Busted", "You got away N times", your best or "New best", the time on the stroke, **Again** and
  "Main screen ›"). No lots, racers or lot question in a run, no lab (`L` does nothing). **Money:** the police's fine
  and escape bonus aren't paid in a run (`copBust`/`copEscape`: `CHASE.on`), so the mode moves no money of its own;
  drift points still bank as always. Whether a run should pay is Artem's call (economy).
  The run's chases have everything in **The police, harder** (cooldown and hiding, backup, roadblocks, spikes, the
  helicopter), as the career's do.

### Career chapters and quests (7 Dec 2026)

Artem: "make the career mode more interesting, more kinds of tasks, races, missions, bounties etc, it will have like
bunch of quests before every boss." His picks: **6 chapters of 4 racers** (in `RIVALS` order, the 4th of each its
**boss**); quest kinds **drift and speed, police, bounties** (not clean runs); quests **only open the way to the boss**
(no money of their own: races and bosses keep their bets); picked on a **chapter screen** behind Career.

- **Data** (`CHAPS`, `QTXT`, `QPOLICE`, `QSTK`). Each chapter: its first three racers (met at the lots as ever,
  `ECON.beat`) and four quests. All seven done, its boss waits at the next lot (`bossOpen`); beating the boss opens the
  next chapter ("Chapter N done"). `chapNow()` is the first chapter whose boss isn't beaten (6: all beaten), `chapBoss(c)`
  = 4c+3, `chapRacersLeft`, `chapQuestsLeft`. `lotRacers()` is who a lot offers (`racersAt`): the chapter's three
  (beaten ones too, for their bets), the boss first once open; every boss beaten, the old rotation (`ECON.rivalN`).
- **Quest kinds** (`QTXT` gives each its title, line, short name and seal kanji):
  - `drift`: `n` points in one chain within `t` s, done the moment the chain's there (a chain already going counts from
    its start, `QST.c0`). Played on the DRIFT LOOP (see **Circuits**).
  - `cam`: past a speed camera at `v` km/h or more, in `n` cameras. Played on the SPEED RING (see **Circuits**). The
    road's own quest cameras (oftener, `QSTK.camP`, `camK`; none in the first 3,500 px, on dirt or on the bridge; their
    flashes start no chase, `camFire`'s `quest`) are still in the code, unused since the circuits.
  - `time`: to the next lot within the par (`questPar`: the road's own pace, `QSTK.pace`, × `f`, + `start`).
  - `esc`: get away from a chase at `st` stars. `hold`: last `t` s with `st` stars on you (`questHolds`: they don't
    lose you meanwhile). `hide`: hidden in the dark (`sdHidden` in a cooldown) from a chase at `st` stars. The police
    quests' stars stay at `st` (`addStar`); busted fails them (`questBust`).
  - `bty`: catch the wanted car (`who`) within `t` s: within `QSTK.near` for `take` s, or past it; it's gone `lose` px up
    the road (not in its first `grace` s). It's a traffic car (`btySpawn`, `tc.bty`) at `p` of the road's pace, its own
    bend grip (`btyLat`), passing slow cars with nothing coming (`btyLine`), changing lanes on the bridge (`btyLane`),
    never making way, not dropped out of sight; a close-up when it comes in view (`CINET.bounty`).
- **Runtime** (`QST`, `questArm`, `questBegin`, `questUpdate`, `questEnd`, `questStop`, `questAgain`, `questDriveOn`,
  `questChapter`). Armed from the chapter screen, a quest waits (`st` `'wait'`) till the main screen's gone, the car's
  out of the lot, not on a side track, not held after a bust and doing `QSTK.go` px/s; then it starts (a banner, the
  police for police quests, the wanted car). While one's on, no lot is asked (`cpWatch`) and the lots switch and `L` are
  off. Done or failed: a banner ('Quest done' 勝 / 'Quest failed' 敗), then the card. Saved in `canyonDriftQuest`
  (`QDONE`, entries `"c.k"`).
- **The chapter screen** (`CHAPL`, `CHAPUI`, `chapLayout`, `chapRoad`, `chapStop`, `chapRows`, `chapNext`, `chapSel`,
  `chapItem`, `drawChap`, `chapIcon`, `chapCheck`, `chapRect`, `chapAct`, `chapPickStop`, `chapStep`, `chapPick`,
  `chapLabel`, `chapOpen`, `chapBack`; `MENU.page` `'chap'`, `MENU.ct` its clock). The main screen's look (black, Dela,
  capitals, `menuBar`s, `MENUA` timings). Since 8 Dec 2026 (later) a **mountain route** (Artem: "redesign this tho
  sections i dont like the concept of its ui"; his pick of three: "Mountain route"): back ‹, CHAPTER N with its class and
  how many of 7 are done, a mark per chapter (gold done); then a road drawn up the screen as the game's road (asphalt in
  `MENUL.slab`, a hairline edge, a dashed middle line) that draws itself in (`draw0`, `draw`) from your car at the foot
  (`drawMyCar`, YOU) to the **summit**: the boss's car with BOSS / name / car on the left and BET / bet / "Locked: N to go"
  / "Waiting at the next lot" / "Beaten" on the right (open: a soft vermilion glow). On the way up, one at each bend
  (`chapRoad`: a cosine either side of the middle, `amp` of the width; `chapStop`), the seven **stops** in `CHAPL.seq`
  (quest, racer, quest…): a quest a round stop with its line icon, a racer a plate with their car (done: a gold tick on
  its corner); each one's title and
  line (`chapItem`: the quest's figure, the bet, DONE, BEATEN) on the outer side of its bend. Done ones gold with a tick,
  the next to do (`chapNext`) ringed in a breathing vermilion, the picked one (`CHAPUI.sel`, null: the next to do;
  `chapSel`) ringed gold. A tap on a stop or the summit **picks it** (`chapPickStop`); the **strip** at the foot (the old
  rows' look: icon or car, title, line) shows the picked one with its action: PLAY / AGAIN (vermilion) for a quest, RACE
  for a racer (beaten ones too: raced again for their bets) or the open boss, a gold tick once the boss is beaten; it swaps with a short slide (`swap`). PLAY arms that quest and drives
  off; RACE drives off (who waits is said once you're out, `QST.say`); a locked boss's RACE shakes the summit
  (`menuLock`). DRIVE ON under it. Career on the main screen opens it (`menuPick('career')` → `chapOpen`, which resets the
  pick). Enter is DRIVE, Esc back, ↑ ↓ the next stop up or down the road (`chapStep`). See-through buttons (`MB.chap`:
  back, `s0`–`s6` the stops, `boss`, `act` the strip's action, `drive`), each saying what a tap does ("Bounty: Night Crow.
  Tap to pick", "Play: …", "Race the boss"; `act` is aria-disabled while it's a locked boss's); every button blurs after a
  tap, so Enter after it drives on. The route takes `route`
  280–640 u, whatever's left; fits 360×640. (Before 8 Dec 2026: a boss card and seven rows with PLAY / RACE each.)
  The career tile shows "CHAPTER N BOSS" (their car, name, bet) where "UP NEXT" was.
- **On the road**: `drawQuestHud` bottom right where the lots switch sits (its seal, name and time or distance left, the
  figure that counts, a thin gold line filling; `questLine`), the banner (`drawQuestBanner` through `drawBanner`), the
  wanted car's tag (`drawBtyTag`, as a racer's in a race) and the card (`drawQuestOver`, `questOverActs`, the cards'
  layout: done → Drive on / Chapter ›; failed → Again / Chapter ›; Enter is the button, Esc the link). The chapter
  title comes in as the main screen's name (`drawMenuTitle` with a name); a tap on the locked boss shakes its card.
- Numbers (`quests.js`, headless, the AI driving, skills fired when ready; `SK=2`: on a camera quest only with a camera
  coming; done of tried, on seeds 1–10). The drift and camera numbers below are from the road, before the circuits;
  theirs now are in **Circuits**:
  - Ch 1: drift 5K 4/4 (10–72 s); bounty 4/4 (7–69 s); camera 85 km/h 4/4; get away ★1 3/3 (31–34 s, once the stars
    stopped climbing: 0/2 before).
  - Ch 2: time ×1.25 4/4 (24/28 s, 29/41 s); hide ★2 3/3 (20–43 s; 0/2 before the cap); drift 10K 4/4; bounty 4/5 (the
    miss was one let go at once after a stop: now a quest waits for the car to be going).
  - Ch 3: camera 92 2/2 (95 km/h failed without timing Nitro); hold ★2 40 s 3/3; bounty 3/3; get away ★2 2/3 (34–99 s).
  - Ch 4: drift 20K 1/1 (22 s); time ×1.15 2/2; get away ★3 4/6 (39–143 s; two busted at 62 and 65 s).
  - Ch 5: camera 100 1/1 (105 failed); hold ★3 60 s 1/2; time ×1.08 1/1 (6.5 of 10 s).
  - Ch 6: drift 35K 1/7 (bests 28–36K; one chain past it was still going at the limit: now a chain past the target
    when time's up runs on till it banks or breaks), so 25K (then 2/2: 31K and 43K in 78–84 s); get away ★4 2/6 (busted at
    14, 96, 176 s), so ★3 (then 1/2: 114 s, one busted at 56 s); hold ★4 75 s 1/1; bounty p 0.98 2/2 (14–23 s).

### Circuits (7 Dec 2026, later)

Artem: "make it more undertsnadable, add some racing tracks for cameras, drifts points, bountry. for drift make a drift
made track that will be loop. for camera, make racng track that will load, it will be a speed track but have turn but not
so aggressive. bounty is a normal map nothing changes." So a drift or camera quest loads a closed circuit; bounty, time
and the police quests stay on the road.

- **The two** (`TRKS`, `trkFor`): **DRIFT LOOP** (風, "Tight bends, left and right", 7,168 px a lap, `hw` 92) for
  drift; **SPEED RING** (光, "Long straights, wide sweeping bends", 11,264 px, `hw` 84) for cameras, with a long top gear
  as on the bridge (`pow` 1.4, `drag` 0.4, `aD` 2, `top` 1.4, through `TRKF` in `drive` and `speedTarget`). `top` was 2
  first: the driver's wanted speed then sat far above what the car reaches, so Rocket pushed up to it (+95 km/h at a
  camera, into the wall after) and Nitro did little.
- **How it's laid** (`trkGeom`, `trkLap`, `trkAhead`, `trkNear`, `trkCam`): a closed B-spline through `ctrl`, resampled
  so a lap is a whole number of `COP.block` road points exactly `DS` apart (`roadAt` counts on it). Laps are added to
  `road.pts` as the car goes (`s` and the heading carry on, so everything that reads the road works), far below the road
  (`TRKK.oy`). The grid `RG` holds the first lap only; `trkNear` maps a hit to the car's own lap. Cameras stand at fixed
  points of the lap (`cams`, road points: where the driver's fastest before braking, read off its speed round a lap),
  the same every lap.
- **The swap** (`trkEnter`, `trkClearWorld`, `trkLeave`, `TRK.save`): under the load screen the road (points, lots, the
  generator's state, the grids, cameras, side tracks, bays) and the car's place are kept, the world cleared (traffic,
  police, chunks, smoke…) and the circuit laid; back to the chapter screen it's all put back and the car parked in a lot
  as usual. On a circuit: no traffic, police, lots, side tracks, animals, buildings or leaves (`raceCalm`, `copSpawn`,
  `offence`, `aniUpdate`, `genChunk`).
- **Its look** (in `bakeNightJob`): the ground as the mountain road's, a mown band past the wall (`TRKK.grass`),
  floodlights on alternate sides (`trkLamps`), kerbs both sides in bends (`kerbK`), tyre walls on the outside of tight
  ones (`trkTyres`, `tyreK`), a chequered line, two grid boxes and a dashed line at each camera (`trkPaint`); no centre
  line. The camera leads along the road (`TRKK.look`, `lead`).
- **The load screen** (`MENU.page` `'load'`, `trkLoad`, `drawTrkLoad`, `trkLayout`, `trkRect`, `TRKL`, `trkGoal`,
  `trkGo`, `trkBack`, `trkReady`, `trkProg`). The main screen's look: back ‹, the circuit's name (`drawMenuTitle`) and
  its line, its map drawing itself in (the line, LAP LINE inside the loop, a gold chevron for the way round, the
  cameras in red, YOU), what to do (`trkGoal`: the goal, the rule, a tip), LOADING
  THE TRACK n% (the ground in view baked; at least `TRKL.min` s) then READY, and START (dim till ready; tapped before,
  it shakes, on its own clock `TRK.lockT`). Enter is START, Esc back. A quest row on the
  chapter screen opens it (`menuUpdate`'s go: `trkFor`).
- **Then** (`trkGrid`, `trkHold`, `trkUpdate`, `drawTrkHud`, `TRKH`, `trkAgain`): the car on the grid, held; the
  banners 3 / 2 / 1 (三 二 一) and Go! (走) a `TRKK.beat` apart with smoke and a jolt, then the launch. Laps counted
  ("Lap n · m:ss"); the map top right, short enough to end over the score (`TRKH`: the line, the start, the cameras,
  you), LAP n at its left on a dab of ink. Done: the card's
  Chapter / Main screen; failed: Again (`trkAgain`: back on the grid, the same quest) / Chapter.
- **Numbers** (`tests/live/track.js`, headless, the AI driving):
  - Drift loop, AI alone, 4 roads: one chain the whole way (1 break in 4 runs, early), no wall hits, ~5K points a second
    once the combo's up: 50K at 19–27 s, 100K at 29–38 s, 200K at 50–58 s, 300K at 70–78 s. Skills: Full Send ~3%
    quicker, no breaks; Nitro (3 breaks) and Rocket (1) put it in the wall; all of them fired when ready, 5–10 breaks.
    So the quests are 50K in 1:00, 100K in 1:00, 200K in 1:15, 300K in 1:20 (done in 71 s on one try).
  - Speed ring, AI alone: 159–172 km/h at the cameras (two a lap). One skill fired on the way up: Nitro 179–278 (more
    the earlier), Full Send 172–197, Rocket 179–185; Nitro and Full Send together 211–315; all five 330–375 (a wall hit
    after now and then). So 150 km/h (the AI alone does it), 180 (one skill), 240 (two together), 4 tries each.

### Fuel and gas stations (8 Dec 2026)

Artem: "add a conector to the gas station, cuz we gonna need fuel now to drive, theres gonna be sometimes in the forest
or sakura a gas stations and u gotta fill gas to your car. 1 full tank = like 30min of game play and cost around 5k."
His picks: an empty tank limps on slowly; the stop is always automatic (under about half, no question); a station is a
short loop off the road, like a service area.

- **The tank** (`FUEL`, `FUELK`, `fuelUpdate`). `FUEL.lvl` is 0–1. It burns `dt × clamp(speed / pace, k0, k1) / (min ×
  60)`: a tank lasts `min` 30 minutes at `pace` 330 px/s (the mountain roads' pace; his 30 minutes), more at speed (up to
  `k1` 1.6: ~19 minutes flat out on the bridge), at least `k0` 0.55 of it slow. It burns only where `fuelOn()`: the
  career's road, races and quests included; not in a Police chase run, on a circuit, in the lab, behind the main screen
  or the away card, nor standing in a lot or a station (`parked`); none while you're away (the away pay is as it was).
  `TEST.noFuel` (on under Playwright) switches all of it off. Saved as `fu` in `canyonDriftSave`; a save from before
  fuel, or a new player, starts at `start` 0.55, so the first stop comes in a few minutes.
- **Under half** (`want` 0.5): "Half a tank: stopping at the next station", and `fuelWants()` (not in a race, a quest, a
  chase or held after a bust) has `spurWatch` take the next station within `GAS.look` (2,600 px) ahead, before anything
  else ("Low fuel: pulling in at the station"). Too fast or sideways at the turn-in (`spurApproach`): "Missed the
  station", and the next one is tried. With less cash than `minBuy` (0.02) of a tank buys, it only pulls in once the tank
  is under `free`. Heading in (and at the station) no new chase starts (`offence`, as after Stop at a lot). A lot before
  the station is still asked about (`cpWatch` only stands back for the other side tracks): while the question is up,
  and in the lot, the station waits (`spurWatch` drops it and takes it up again after).
- **Empty** (`FUEL.lim`, eased in over 1.5 s): "Out of fuel: crawling to the next station". The driver's speed is capped
  at `limpV` 120 px/s (`planDrive`), power ×`limpPow` 0.3 and the slide cut to `limpSlip` (`skUpdate`), the skill row
  goes (`skShown`, `skCan`), and the engine coughs every 0.9–2.6 s (a jolt to 0.8 of its speed, a puff out of the back).
  Lots are still asked about at a crawl (`cpWatch` reckons with at least `CPK.vIn`: at 150 its window closed before it
  opened).
- **The stop** (the side tracks' driving, `SD`: `'in'` → `'fill'` → `'out'`; `sdGas()`): braking for the lane, along it
  to the second island's pump (`sp.park`), lights on all the way (no hiding at a station: `sdHidden` skips it). Then
  `fuelFillStart`: in goes the rest of the tank, or what the cash pays for (`price` ¥5,000 a full tank, his number: the
  cost is the price × the part filled), taking `fill0` 1.4 s + `fillK` 3 s × the part filled. Each frame `fuelFillStep`
  raises the tank and ticks the cash (`SCORE.total`) down; done: "Tank full -¥X" or "Filled to N% -¥X", and saved. Not
  enough cash to reach `free` (0.12 of a tank, ~70,000 px: past the next station, ~42,000 px on, ~60,000 at most): it's
  topped up to that on the house ("No cash: a little on the house"). A hose
  runs from the pump to the car, and over the car `drawFuelTag` shows -¥X and the tank filling. Then out along the lane,
  waiting at its end for a gap (`gasJoinClear`: no car coming within 650 px behind or 800 px ahead of where it joins, no
  police within 500 px, or 6 s at most), and on. A chase starting meanwhile cuts it short (on the way in: on through
  without stopping, `sdThru`).
- **The gauge** (`drawFuelGauge`, in `drawScore` under the cash, while `fuelShown()`): a pump, the tank as a gold stroke
  (vermilion under `low` 0.2, flashing when empty), a tick at half.
- **Stations** (`GAS`, kind `'gas'` in `SPUR.list`), laid in two steps:
  - The generator keeps a straight for one (`rGas`, in `rFeature`, before forks): on Tarmac and Sakura (`gasStage`), once
    `GAS.acc` (px laid there since the last) passes `every` 10,000, at least `afterPad` 700 px past a lot, `padRoom`
    1,800 before the next and `jnGap` 320 past a fork. It turns to within `aMax` of up, then runs straight for `str`
    1,150–1,260 px, its points marked `gs` (nothing else is laid on them: `spurPlain`). The next lot moves on as far plus
    `padMore` 1,200 and the next fork is kept `jnGap` on. Without that, stations cost about a paved fork in three: they
    took the room a fork needs before the next lot.
  - `spurScan` lays the station on it (`gasTry`, `GAS.lag` 1,700 px behind the road being made, before the hide tracks):
    `len` 720–780 px of the straight, on either side (`gasGeo`). Its frame `sp.fr` (u along the road, v out from its
    edge `sp.W`); the lane (`hw` 24) from the road's edge out to the forecourt's line `lane` 70 px out, along it and
    back (`ramp` of its length at each end); `sp.park`; its ground (`sp.chk`, an 11 × 9 grid over the apron) clear of
    everything (`spurClear`). Refused (`spurWhy` `g:…`): `short`, `kind` (dirt or the bridge), `bend` or `dev` (the road
    wanders more than `dev` 70 px under it), `junction` (within `jm` 160 px of a fork), `lot` (within `lotPad` 900 px),
    `camera`. `gasIn` (in `onSpur`) keeps trees and buildings off it; `gasUV` / `gasAt` convert to and from its frame.
  - On 12 roads (`gen.js`, seeds 5–16, 120,000 px each): 43 stations, one every ~42,000 px (~2 minutes of driving);
    forks 85 (85 before stations), O's 38 (35); lots about 3% fewer.
- **Its look.** Baked: `gasGround` on the ground layer (shade, gravel, a concrete apron with joints, the asphalt lane
  with dashed edges and arrows, two pump islands with striped ends, pumps and bollards, the canopy's legs, three bays by
  the shop with a parked car (the traffic's art), a price sign); `gasShop` (the convenience store, `BLDS[3]`, as a
  building); `gasLamps` (six cool-white canopy lights and a red sign glow in the light map); `gasLit` (the pumps' displays
  and the sign, self-lit). Each frame, over the cars (`drawGasRoofs`, after `drawTunnelRoofs`): the canopy (its shadow, a
  dark roof with panels, a white fascia with a vermilion band, a glow) with a vermilion GAS seal (Latin in Dela: 油
  isn't in the cut-down Yuji font), see-through (`sp.ck`) while your car's under it. No real brand anywhere.
- Only your car uses stations; the traffic and the police drive past.
- Circuits keep `SPUR.ig` and `GAS.next` aside with the road (`trkEnter` / `trkLeave`).
- **Numbers** (`tests/fuel/gas.js`):
  - A stop at 0.3 of a tank: in, filled to full (¥3,512), out after waiting 1.35 s for traffic, no hits; at 412×868 and
    360×640.
  - Empty: it crawled at 113–117 px/s with the slide under 0.07, pulled in and filled from empty for ¥5,000.
  - A review found four bugs, fixed the same day: a lot just before a station was never asked about with the tank under
    half (seed 5: a lot 1,290 px before one); at a crawl no lot was ever asked about; a broke car with 5–50% of a tank
    pulled in at every station for nothing; a chase starting on the way in still stopped at the pump. Checked after:
    the lot asked and then the station (no answer, and Stop, Drive on, then the station, seeds 1 and 5), a lot asked at
    114 px/s, a chase on the way in on through (no stop), broke at 0.3 driving past, broke at 0.05 pulling in.
  - Long drives (`drivehits.js "1 2 3 4" 200`, from 0.52 of a tank, `X='D.FUEL.n'`): 335 px/s, 0 wall hits, 5 car
    bumps (0 big), 2 stops (¥2,682 and ¥2,809); the same build with fuel off 347 px/s, 2 wall hits (0 big), 1 car hit;
    the build before 323 px/s, 1 (0), 5 (2). The roads differ, so it's noise.

### Tuning (8–11 Dec 2026, removed)

Built 8 Dec 2026 ("add tuning": six parts in five stages on the racers' 1–10 scale, paint, rims, a wing, underglow, a
screen of the car with callouts), removed 11 Dec 2026 (Artem: "But the tuning remove it at all"): the screen, the parts,
the looks, `paintCar`, the save (`canyonDriftTune`, no longer read) and the main screen's tile. What's left: `TUN0` (the
stock car's stats, power 4, top speed 3, grip 5, as before tuning), `applyTune` (the stock car and the skills burning),
`myRacer` (reads `TUN0`), `myCarImg` (your car's picture) and a plain `drawMyCar` (the chapter screen's YOU, old game
only). The code is in git history (commit `5114e7f` and before) if he wants it back. `tests/tune/*` is out of date.

### Hills (9–10 Dec 2026)

Artem: "make the map sometimes visible thats its not flat it may be hills and downhills i hope u understood my request."
Asked, he picked all three: **feel it** (camera and car), **see it** (ground and roadside) and **blind crests**.

- **The profile** (`HILL`, `hillOf(s)`, `hillZ(s)` height in px, `hillG(s)` grade, `hillK(p)` 0–1 how far up its hill a
  point is). The road stays flat on the map; a hill is a height profile along it, `{s0, sc, s1, kind, H, side, ga, gb, id}`
  (`sc` the top, or a dip's bottom; `ga`/`gb` the steepest grade each side in %, as the signs say; `side` the mountain's
  side, +1 right, from where the road faces north as `finalizeWidths` reckons it). Three kinds (`kinds`): `hill` (H 24–46
  px, a smoothstep each side, grades 6–10%), `dip` (−22 to −36) and `jump` (H 20–30, a ramp ending at full slope at the
  top, `hjp`, `gj` 1.45 × steeper: the only kind the car leaves the ground over). Never on the bridge (its stage and
  `TUN.len` + 900 round it), a gas station's straight, a lot (± its half-length + 150), a fork or O (± 100), a tunnel, a
  side track or branch, or ground already baked. The road points carry `hl` (their hill). Off with `?hills=0`; none on a
  circuit (`hillZ`/`hillG` give 0 there; `trkEnter` keeps them aside with the road).
- **Laid as the road is made** (`hillScan` in `ensureRoad`, before `finalizeWidths`; `hillTry(i)`): decided `head` px
  short of the road's head (nothing laid after can reach back onto them), a gap `gap` 700–1,800 px between them, and
  every `freeE` 3,500–6,000 px a longer one (`gapL` 2,100–2,700) so the police's hiding tracks still find room. The side
  tracks are decided after the hills (`spurScan` waits for `hillDone()`; `spurClear` refuses `:hill`, as wide as the
  hill's side is drawn). **Jumps** need a straight, which the twisty roads seldom give, so the generator lays one
  (`JUMPK`, `jumpDue`, `rJump` in `rFeature`, after gas): every `every` 8,000 px off the bridge, clear of lots
  (`afterPad`, `padRoom`) and forks (`jnGap`; the next fork and O kept `jnAfter` on), a 700–820 px straight; its crest
  is queued (`HILL.jq`) and the hill laid there is a jump. `HILL.n` counts each kind, `HILL.why` why one wasn't laid.
  A queued jump stays queued till it's laid (refused, it's tried again further on till it's passed: `jumpLate`); after a
  hill the scan resumes just past it (`s1` + `post` + `pre`) and skips on to `next`, unless a jump's straight comes
  sooner. `tests/hills/gen.js` on 4 roads × 60,000 px: 26 (7 hills, 7 jumps, 12 dips), one every ~26 s of driving,
  **3.0 a minute off the bridge**; hiding tracks 12 against 15 without hills.
- **Feel it** (`hillAir` in `updateCar`, `hillLand`, `updateCamera`, `speedTarget`, `planDrive`, `drawCar`):
  - Along the slope `gK` (300 px/s² a unit of grade) pulls the car back on a climb and on down a descent, and the
    driver's cruise speed is ×(1 − `vK` 1.4 × the grade ahead): slower up, faster down (bends set the pace more often).
  - `hillCarReset` (the car put in a lot under the main screen, `menuPark`, or on a circuit's grid, `trkGrid`): on the
    ground, the camera's hill zoom 1, the headlights level, no crest dark.
  - The camera eases in by `zK` a px of height (and out in a dip), at most `zMax` 11%, at `zE` a second (`HILL.zc`, times
    `cam.z`).
  - Over a jump's crest the ground falls away faster than gravity (`G` 340) pulls the car: it's in the air (`car.air`,
    `car.zc`, `car.vz`, `car.za` its height over the ground). It's judged by how far the grade drops in a step (`car.hg`
    the last step's) × the speed, not by the vertical speed's drop, so a knock that takes speed off on a climb doesn't
    launch it (a 35% knock mid-climb at up to 420 px/s: no take-off). Then the tyres grip at `airGrip` 0.06, its spin dies at `spin`,
    no skids or dust. Drawn bigger by `airK` (0.02) a px up (~10% at 5 px; at 0.006 it didn't show at the game's zoom),
    its shadow pulled away toward the moon (`lift` × its height), smaller and fainter (on the dark dirt it hardly shows). Landing (`hillLand`): sparks (dust on the dirt) and smoke from the wheels, a jolt
    (`cam.shake`), a bounce (`car.bnA`, `bnT`), up to `lossMax` 3% of the speed lost. The driver straightens up for it
    (the slide's angle × `jumpSlip` 0.4 from `jumpIn` px + 0.6 s of speed before the crest till 90 px past it, and in the
    air). The racer's car jumps too; the lab's ghosts feel the slopes. Hooks: `HILL.jumps`, `lands`, `airMax`, `jumpV`,
    `landV`.
- **See it** (`HILLD`, `hillRuns`, `hillWid` (`p.hW`), `hillRoom` (`p.hr`), `hillBand`, `hillGround`, `hillCreeks`,
  `hillLight`, `hillTree`, `hillSigns`, `drawHillSigns`, in `bakeNightJob`): each side of a hill as wide as how far up
  it the point is (at most the room before another road, `hillRoom`):
  - the mountain's side: a **rock cutting** (`cut` 58 px) in three bands from a dark foot to a lit lip (`WALLC`, by how
    the face looks at the moon), the gravel's grain multiplied in, strata, cracks, a dark gutter; the trees on top of it
    (further out, a little bigger); its shadow across the road when the moon's behind it (in the light map);
  - the other: a **drop** (`drop` 120) of dark scree past the rail, the light map darker down it (`dropA`), the trees
    down there smaller and further out, more small tree tops below (`far`);
  - a dip: earth and grass **banks** both sides (`bank` 56) and a **creek** under the road at its bottom in a culvert
    (`creek`: its concrete headwalls along the rail; no trees on it, and the dip's climb sign stands just past it);
  - the ground's moonlight follows the slope (`hillLight`: a climb facing away from the moon in shade, a descent lit);
  - a yellow **gradient sign** at the foot of each slope on the left verge (`sign` 28 px: the slope and its %), lit by
    headlights (the self-lit pass), no tree over it.
- **Blind crests** (`hillUpdate`, `drawHillDark`, `drawHillBeams`, `HILL.blind`): coming up to a hill's or a jump's top,
  everything past the crest's line goes dark (`HILL.dark`, from `far` 760 px before it, strength by the hill's height)
  and opens up `open` px before it's `near`; drawn over the cars, under the HUD. As the road falls away ahead the
  headlights tip up (`HILL.tip`, from the grade here against ~90 px on, 1 in the air): the beam on the road fainter and
  shorter, two long faint shafts over the dark into the sky, coming back down past the top.
- **Numbers** (`tests/hills/jumps.js`, AI driving, traffic): 11 jumps on 4 roads: every one left the ground, 0.17–0.47 s
  in the air, 1–9.4 px up, 32–173 px through the air, landing impact 26–89 (km/h 55–111 at the lip); 0 car or wall hits,
  0 stuck (one run before the review's fixes had a wall touch at 65 km/h, not there in the next: traffic luck). Hills: 4–11 km/h slower at the top
  than with the slope's pull off (no traffic, 3 roads); the camera 1.033–1.057 over a jump, 1.055–1.10 at a hill's top,
  0.92–0.96 in the dips. The first jumps fall in the sakura (stage 3) and on the dirt (stage 4): the first Tarmac stage
  is before the first jump is due, so a Tarmac jump is rare on a fresh road.
- **Regressions** (9 Dec 2026): `drivehits.js "1 2 3 4" 200`: 321 px/s, drift 49%, wall 3 (0 big), car 6 (1 big), bridge
  541 px/s (v3 330 px/s, 2 (0), 2 (1); the roads differ, so noise). `forkdrive.js "1 2 3" 2`: 6 forks, 0 of everything.
  `lotcars.js` (`STOP=1`, seeds 1 5): 0 touches of a parked racer. `stoptap.js "1 5" 150 "2"`: 10 of 10 Stops pulled in.
  A drift circuit: no hills there (height and grade 0, the camera at 1, never in the air), and back on the road the hills
  are as they were and the car drives over them.
- **A review** (a separate agent, proved first on a copy with one planted slip, which it found) found five more, fixed
  the same day: a queued jump dropped if the scan had already moved past its start (and before its other checks); the
  culvert's headwalls turned 90°; a dip's second sign standing in its creek; the car's height, bounce and the camera's
  hill zoom kept when the main screen parked it in a lot (or a circuit's grid); a knock on a climb launching the car.
  Its seventh, unconfirmed: `hillRoom` is worked out the first time a piece near it is baked, so road laid after that
  (a feature dipping back up to 700 px) isn't in it; none seen.
- **Bake cost** (90 s of driving, seeds 2 and 3, against `?hills=0`): 3.4 ms a map piece against 2.9–3.2 (about 0.3 ms
  more), the worst piece 9 ms against 9.

### A living night (`FX`)

- `fxUpdate`, `drawFxLow` (near the ground) and `drawFxHigh` (the sky).
- Fireflies along the verges off the highway, moths round the street lamps, now and then a pair of eyes in the trees
  that vanish as you come close.
- On the bridge, fireworks over the bay every few seconds: a shell climbs, bursts into a ring, its flash lights the
  water. They burst off to the side of your lanes, near the top of the screen.
- Braking traffic throws red light on the road behind it.
- **Animals** (`ANI`, `aniPick`, `aniUpdate`, `drawAnimal`; Gemini art). Small, about their real size against the car
  (deer 30 px, boar 24, fox 18, tanuki 15, cat 13, owl 30 across; the car is 60): just a sign of life. **On the ground
  they're only ever seen on the asphalt** (Artem: don't show them running off the road): one waits in the trees beside
  the road ahead (`wait`, hidden), steps out onto the edge (`out`) and stands there with glowing eyes (`stand`), or
  dashes across (`cross`, 30%); as you come near (sooner the faster you are), or a car of the traffic comes by, it runs
  back (`run`). The moment it's off the asphalt again it's gone. `m.on` (on the asphalt, worked out after it moves) is
  what decides if it's drawn. A wide pale rim (`ANI.rim`, two rings, alpha 0.22) keeps them readable at that size; the
  owl flies over anywhere and its shadow is a black silhouette (`ANI.shade`; Safari has no `ctx.filter`). Ground animals
  are drawn in `drawFxLow`, the owl in `drawFxHigh`.
- The horn's "beep beep" is the Gemini sticker `IMG.hud_waves`, cut into its three strokes and small (`HORNW.h` 30 px)
  off the car's nose: on each beep (0 and 0.17 s, as `hornSound` plays them) the strokes ripple out inner to outer, each
  popping a little, then the lot fades (`drawHorn`).
- Fewer of everything at lower quality tiers (`TIER`).

### HUD style ("Touge" ink)

- Japanese ink brush with red seals. Artem picked this after rejecting a digital-dashboard look.
- **Palette** (`INK`): ink `#120e0c`, paper `#f6f0e3`, shu vermilion `#e5432f`, gold `#ecc35f`.
- **Fonts** (`HUDF`): `dela` for Latin and numbers, `yuji` for kanji.
- **Sizes and spacing** are in `u = PX` units.
- **Helpers:**
  - Strokes: `inkStroke`, `drawStroke`, `drawStrokeOut`.
  - Seals: `inkSeal`, `drawSeal`, `sealText`.
  - Text: `inkText`, `inkMeasure`.
  - Buttons: `tapStroke`, `tapText`.
  - `slapS` is the stamp-in animation.
- **The speedometer** (`SPD`, `spdShown`, `spdUpdate`, `drawSpeed`; Artem, 8 Dec 2026: "add speedometer in the right
  bottom corner. minimal, just numbers on the corner"): your speed in km/h (`COP.kmh`), the figure alone in Dela
  (`size` 24 u, `side` 14 u in from the right, `op` 0.92), on the skill row's middle line, eased at `k` 10 a real
  second. On the road, races, chases, quests and circuits; it fades with the lot question (its buttons are down there),
  the pick screen, the main screen, the away card and the chase / quest cards; the lab has its own HUD.
- **Pieces:** `drawScore` (top), `drawPoliceHud` (top right), banners (`drawBanner`, `drawCpBanner`; the stage kanji
  are in `STAGE_KANJI`), the verdict and the away card (`drawAway`).

### Test hooks

`window.__drift` exposes the internals:

- **Time:** `advance(sec)` steps the game at 1/60 s.
- **One finger:** `ONE` (`hold`, `lat`, `drive`, `taps`, `held`), `ONEK`, `keys`, `pointers` (Sets: add `'Space'` to `keys`
  to hold), `oneMeet(tc, d)`, `oneOver(why)`, `oneAgain()`, `oneLanes(s)`, `oneUpdate(dt)`, `NPK`, `npAt(s)`, `npRaw(i)`,
  `HUNT` (`tc`, `next`, `n`), `HUNTK`, `huntSpawn()`, `huntDrop(why)`; the run is `CHASE` (`d`, `near`, `head`, `pass`,
  `over`, `best1`).
- **The juice:** `JUICE` (`n` counts: `near`, `head`, `crash`, `buzz`, `stamps`, `sparks`, `debris`, `rushMax`, `feverT`,
  `stops`; `rush`, `fever`, `hs` the hit-stop, `stamps`, `wreck`, `want`), `JK`, `JWORDS`, `juiceOn()`, `juiceNear(tc,
  head)`, `juiceCrash(x, y, nx, ny, imp)`, `juiceStamp(kind)`, `SLOW` (`k` the pace this frame, `b` the eased slow-mo),
  `askSetLayout()`, `HUDL`. `TEST.noJuice` (or `?fx=0`) turns it all off.
- **Objects and helpers:** `road`, `car`, `cam`, `TRAF`, `COP`, `CP`, `RACE`, `RIVALS`, `SCORE`, `HWY`, `TRAFH`,
  `SWG`, `SWS`, `SWIM`, `HORN`, `HORNW`, `TSTY`, `AVOID`, `DODGE`, `SPLIT`, `PCTL`, `AI_K`, `COPD`, `FX`, `ANI`, `RGAP`, `carS()`,
  `roadInfoAt(x, y, hint)` (lat, hw, i), `view` (`[ZOOM, PX, SW, SH, LCAMX, LCAMY]`), `setQ(q)`, `playerRoad()`, `hwyAt()`,
  `speedTarget()`, `offScreen()`, `cpGo()`, `cpAnswer(stop)`, `askOn()`, `ASK`, `ASKUI`, `ASKSET`, `askSetTap()`,
  `STUCK`, `SOLID_HIT`, `MENU`, `MENUL`, `MENUA`, `PARK`, `PARKK`, `CHASE`, `menuOpen()`, `menuCareer()` (at once, no animation), `menuPick(k)`, `menuPark()`, `menuLayout()`, `menuSealShown()`,
  `chaseStart()`, `chaseStop()`, `chaseOverLayout()`, `raceStart()`, `resetStats()`, `SPUR`, `BAY`, `spurGap`, `onSpur`,
  `SD`, `SDK`, `COOL`, `COPX`, `CHK`, `copBust()`, `RPARK`, `RPARK_HIT`, `rparkUpdate()`, `racersAt(pd)`, `CINE`, `CINEK`, `CINES`, `CINEB`, `CINEBAG`, `CINET`, `BCREW`, `BCREWK`, `BUSTK`, `cineGo(kind, tgt, r)`,
  `cineBust()`, `cineWant(kind)`, `QST`, `QSTK`, `CHAPS`, `QTXT`, `QDONE`, `questArm(c, k)`, `questStop()`, `questEnd(ok, why)`,
  `questAgain()`, `questDriveOn()`, `questChapter()`, `questOverActs()`, `chapNow()`, `bossOpen(c)`, `lotRacers()`,
  `chapRacersLeft(c)`, `chapQuestsLeft(c)`, `questSave()`, `btySpawn()`, `chapOpen()`, `chapBack()`, `chapAct(key)`,
  `chapPick(what)`, `chapLayout()`, `chapRect(L, key)`, `chapRows(c)`, `CHAPL`, `menuOpen('chap')` (the chapter screen at once), `TRK`, `TRKS`, `TRKK`, `TRKF`, `TRKL`, `trkGeom(kind)`, `trkLoad(c, k)` (the main screen up first: `menuOpen('chap')`), `trkEnter(kind)`, `trkLeave()`, `trkGo()`, `trkBack()`, `trkAgain()`, `trkReady()`, `trkProg()`, `trkLayout()`, `trkGoal(q)`, `RBL`, `RBK`, `PUNC`, `PUNCK`, `HELI`, `HELIK`, `sdHidden()`, `coolStart()`, `rbPlace(lone)`,
  `heliStart()`, `copSpawn(kind)`, `copChase(stars)`, `addStar()`, `spurWatch()`, `sdStart(w)`, `sdOut()`, `sdDrop()`, `planCars()`,
  `JN`, `JNK`, `JNF`, `BG`, `gen`, `jnForkAt(s, m)`, `jnForkGeo(J)`, `brNear(J, x, y, k)`, `jnWall(...)`, `trafAt(s, dir)`, `place(s, lat, v)`, `SKILLS`, `SKI`, `SK_KEYS`, `SK`, `SKK`, `SKP`, `SKX`, `BT`, `DEC`,
  `SKFX`, `SKBT`, `SKL`, `skFire(i, force)`,
  `skTap(i)`, `skCan(i)`, `skLayout()`, `NOS`, `nosXY()` (the Nitro seal), `nosTap()`, `nosFire()`,
  `myRacer()`,
  `FUEL`, `FUELK`, `GAS`, `gasUV(sp, x, y)`, `gasAt(sp, u, v)`, `fuelFillStart()`, `fuelWants()`, `LOTK`, `lotKind(pd)`, `SPD`,
  `TUN0`, `applyTune()`, `myCarImg()`, `CARS`, `carIdx`, `drawMyCar(x, y, len, rot, a, steer)`, `CHAPUI`, `chapSel(c)`, `chapNext(c)`, `chapPickStop(n)`,
  `chapStep(d)`, `chapStop(L, j)`, `chapItem(c, n)`,
  `stats` and more.
- **Flags** in `TEST`:
  - `noTier` keeps the quality from dropping.
  - `hold`, `noAI` and `auto` control who drives.
  - `goal` forces the swim's lane in tests.
  - `noRivalEdge` switches off the racer's edge catch.
  - `noStuck` switches off the stuck reset (it's also off with `noAI`).
  - `autoStop` says Stop without asking, and only at lots with a racer you can pay and no police on you (the old rule).
    It's on by itself under Playwright (`navigator.webdriver`), so the older lot and race tests still stop and see no
    slow-mo; set it to `false` to see the question.
  - `cine` turns the close-ups and the busted cutscene on; off under Playwright, so set it to `true` to see them
    (`CINE.force = 'iris'` etc. for one look only).
  - `noRpark` makes the racers parked in the lots see-through again, as before 6 Dec 2026.
  - `noFuel` switches fuel off (no burn, no stops, no gauge). It's on by itself under Playwright, so the older tests
    drive as before; set it to `false` for fuel.
  - `noJuice` switches the juice off (one finger's effects: hit-stops, words, the rush, fever, crash drama, the buzz).
    The juice is only on with one finger, so the older tests never see it.

## Testing

- **Setup.**
  - Tests use headless Chromium through Playwright, with `--use-gl=swiftshader`. The newer scripts are Node:
    `NODE_PATH=$(npm root -g) node tests/<folder>/<script>.js …`. The older ones (`*.py`, `tests/hwy/` and part of
    `tests/live/`) are Playwright for Python, which isn't installed in these sessions: port one to Node to use it.
  - Serve the repo on port 8765 first (`bash tests/serve.sh`).
  - Disable the page's own `requestAnimationFrame` loop in tests (`window.requestAnimationFrame = () => 0`) and step
    with `D.advance()`. That makes runs fast and much more repeatable.
  - Seed `Math.random` in an init script for fair A/B comparisons (see `tests/hwy/sweep3.py`).
- **Main scripts** (in `tests/hwy/` unless noted):
  - `par.sh N "seeds" "cfg" …` runs `sweep3.py` for each config and seed and sums them up: average speed, slow moments,
    drift share, wall and car hits, passes. Use it for any change to the highway AI. A config is JS run against
    `D = window.__drift`, e.g. `"D.TRAFH.n = 22"`.
  - `vtest.py 0|1 NT "cfg"` gives the highway speed with no traffic or with traffic.
  - `hitdbg.py SEED NT "cfg"` prints the second before every wall or car hit.
  - `diag2.py` traces the swim plan.
  - `lat2.py` measures the swing size.
  - `palook.py` covers the stop at the bridge's parking area.
  - `pickshots.py W H tag` screenshots the pick screen (first racer, third racer, not enough cash).
  - `parace.py` runs a race starting from the parking area.
  - `arealook.py` runs a full 5-area race.
  - `tunchk.py` checks traffic at both tunnels.
  - `soak2.py` races at lot after lot.
  - `prof.py` gives frame cost.
  - `vid.py SEED OFFSET FRAMES` writes JPEG frames; turn them into a clip with ffmpeg.
  - `tests/racers/regress.py` is the regression for lots, races and the lab during a race.
- **Scripts from 4 Dec 2026** (in `tests/live/`, already pointing at `localhost:8765`):
  - `offroad.py SEED SECS [race|cop]` counts traffic, police, the racer and your car past the asphalt edge.
  - `racecalm.py SEED` shows the traffic in the first seconds after a race's go.
  - `freelane.py SEED SECS "cfg"` and `flab.sh SECS "seeds" "cfg" …` measure the free lane: walls of four cars across all
    lanes, speed, hits, honks.
  - `mtn.py SEED SECS "cfg"` and `mtab.sh` measure mountain roads with traffic: pace, slow time, hits, honks, and how
    long each honked car takes to let you by.
  - `copdirt.py SEED SECS "cfg"` measures a chase on dirt (police speed and slide, do they keep to the road).
  - `racegap.py SEED RIVAL "cfg"` races one racer and gives who was over each line first and by how long.
  - `fxshots.py SEED OUT tar|dirt|sak|hwy SECS` takes stills of the effects; `clip.py` and `clip_honk.py` record clips.
    `anishots.py` takes stills of the animals (env `FRAMES`, `DT`).
  - `mtrun.sh "cfg" "seeds"` runs `mtn.py` on 16 seeds of 70 s (env `PORT` for another server): mountain pace, the share
    of time following (`fol`, with `why`), the share on the left half (`left`, the other way's side) and every hit
    (`TEST.hitLog`: speed, angle, `DODGE`, calm and the car hit). `mtn_hist.py` and `mtn_dbg.py` trace single runs.
  - `clip_pass.py SEED OUT [from] [clips]` records the AI passing out on the other side, at double resolution, with
    your car's screen position per frame (`TRIGGER=honk`: the horn instead); `passmp4.py OUT_DIR OUT.mp4 [clips]` turns
    that into a close-up clip that follows the car (env `AT`: how far down the frame it sits).
  - `aniclip.py SEED OUT [from] [clips]` records animals close up as they come onto the road and checks that none is
    ever drawn off the asphalt (use `AT=0.45` with `passmp4.py`).
  - `racetag.py W H SEED RIVAL OUT [frames]` races one racer and grabs the name tag over their car (`_near`, `_crop`), them
    leading on the gap stroke (`_ahead`; pick a strong racer, e.g. 21), and with `frames` a clip from the countdown.
  - `askstop.js SEED SECS OUT` (Node: `NODE_PATH=$(npm root -g) node tests/live/askstop.js`) runs the "Stop at the
    lot?" question three ways (no answer, Stop, Continue) and prints how long it was up and what came of each lot
    (`SHOTS=1` for stills, `CASH=0` for no racer you can pay). Times are real seconds (with the slow-mo). Python
    Playwright isn't installed in every session; Node's always is.
  - `stoptap.js "seeds" SECS "R1 R2"` taps Stop R real seconds after each question comes up and counts the lots it
    pulled into and why the rest failed (`HOLD=1`: you hold Space from the tap on).
  - `asktoggle.js [seed] [out]` (env `W`, `H`) takes stills of the "Lots: ask" switch on, with the question, and off, and
    checks a tap mid-question, a long stretch with it off and turning it back on.
  - `stuck.js "seeds" SECS` pins your car and the racer's (in a race) until the stuck reset comes, then counts resets in
    plain driving.
  - `drivehits.js "seeds" SECS "cfg"` drives every area with a change (`LOG=1`: each big hit, with the nitro's state)
    and `bridgehits.js` drives the bridge (as `sweep3.py`). Stock, 4 roads × 200 s: about 280 px/s on mountain roads, 7
    car hits (1 big); 12 × 28 s on the bridge: 607 px/s, 1 car hit.
  - Skills: `skills.js OUT [ids]` (env `W`, `H`) stills of the bar (ready, mixed), a real click on every tile, the keys,
    then a still of each skill burning (whole screen and close round the car). `skillab.js "seeds" N id [SECS]` drives
    the same stretch twice (the car put back), with the skill and without, no traffic: the fair test, since loads aren't
    repeatable (still noisy: ±5% between runs; use 12+ stretches). `skill9.js "seeds" [ids]` measures Part, Empty,
    Bullet Time, Smoke and Decoy (cars moved over, cleared, the world's pace, seconds to escape; `none` for a chase with
    nothing fired). `skillrun.js "seeds" SECS id` fires one again each time it's ready over a long drive: speed and hits
    burning against not (noisy: traffic luck). `slippass.js "seeds" N` puts a slow car ahead and times the pass, with
    Slipstream every other time. `skillrace.js OUT` checks the bar on a race's grid and pulling out of a lot, and
    Rocket's launch. All take env `CFG` (JS against `D`) where it makes sense.
  - `pileup.js "seeds" SECS OUT` finds pile-ups on mountain roads (3+ cars within 90 px, all nearly stopped, for 1 s; env
    `SHOTS=1` for stills) and counts traffic bumps and your hits. `headon.js [style] [lat]` sets two cars of one style
    head-on at a run of places and says whether they got by each other.
  - Up the middle: `split.js "seeds" SECS "cfg"` drives mountain roads (police and lots off) and gives pace, the share
    following (and why), splits and hits (`LOG=1` each hit; `PAR` pages at once; `D.SPLIT.on = false` for the old
    driver). `splitcase.js "seeds" N [ahead] [speed] [meet s]` stages it: a slow car ahead in your lane and one coming,
    timed to meet you there, every other time with SPLIT off (`SPLIT.p` = 1; `LOG=1` hits with a trace).
    `splitclip.js SEED OUT [clips]` records stretches of ordinary driving where it goes up the middle; then
    `python3 tests/live/passmp4.py OUT OUT/split.mp4`.
  - Main screen: `menu.js OUT [seed]` (env `W`, `H`; `ONLY=1` for the main screen's stills alone; `NOART=1` blocks the
    photos, for the code-drawn tiles) takes stills of the
    main screen (fresh, then with racers beaten and a best run), the road, a chase run and its card, and clicks the
    see-through buttons and presses the keys (Continue, the seal, Start, Again, Esc), printing what each did.
    `menuanim.js OUT [seed] [career|chase]` (env `W`, `H`; `CLIP=1` for frames at 30 a second, then ffmpeg) takes stills
    through the main screen's intro, the car parked under it, a real press and click on a tile, the tile going, and
    the car starting up and pulling out, printing the car's state (parked, lights, speed) at each step.
  - The police, harder (5 Dec 2026): `chasesoak.js "seeds" MAX` starts Police chase runs and logs every event (stars,
    lost them, hiding, spotted, escapes, backup, roadblocks, spikes, the helicopter) till busted. `hide.js SEED
    hide|bay|cut [OUT] [N]` puts the car before the next hiding place in a cooldown (or a shortcut) and logs the way in,
    hiding and out (env `SHOTS=1`, `V`, `STARS`). `roadblock.js "seeds" [OUT]` sets a roadblock ahead in a chase (env
    `STARS`, `LONE=1` a lone strip, `GHOST=1` Ghost fired before it, `SHOTS=1`, `CFG` JS against `D`). `heli.js SEED [OUT]` (env `W`, `H`) calls the
    helicopter in and logs it. Runs of 90 s on 6 roads: 1–2 escapes each, the same as before; 3 roads × 150 s of plain
    career driving: 310 px/s against 311 before, hits the same (noise), no hit on a side track.
  - Chase driver and close-ups (5 Dec 2026, later): `busttrace.js "seeds" MAX` (env `RUNS`, busts per seed, default 3)
    runs Police chase runs (Again after each bust) and, for each bust, prints the 4 s before it every 0.25 s (speed,
    target, bust bar, stars, police on you, following and why, punctured, the police ahead and behind, traffic ahead,
    stuck) with a guess at why it was slow; it sums the reasons and the times lasted (env `CFG`: JS against `D`, e.g. `Object.assign(D.CHK, {split: false, stuck: false, copM: 0})` for the old driver).
    "1 2 3 4 5 6" 600 takes about 45 minutes. `cineshots.js OUT [seed] [kinds]` (kinds `chase heli block spikes lone
    bust`; env `W`, `H`, `DPR`, `CLIP=1` for frames at 30 a second, `STYLE` one look only: `frame lines iris panel cuts`,
    busted `frame iris lines`) stages each close-up with `TEST.cine` on and takes stills going in, held and coming out
    (bust: the car slowed until the police catch it the usual way).
  - Lot cars (6 Dec 2026): `lotcars.js "seeds" SECS [OUT]` rolls your car at a parked racer (it must bounce off, never
    through: along and across offsets each frame; skipped with `STOP=1`, where the lot stop takes the car over), then
    drives past lots (env `STOP=1`: stops at each and drives on, cash to pay) counting every touch of a parked racer, pace and car hits (env `CFG`, e.g. `D.TEST.noRpark = true`).
    `donutlot.js "seeds" N` puts your car 520 px before each of the next N lots with racers (no traffic or police) and
    has it do a donut there: per lot whether it orbited, how far out (`dmax`, from the painted circle), the closest it
    came to a racer (`near`, centre to centre), hits, wall hits and frames off the asphalt (`TR=1`: the frames before
    the closest pass under 60 px).
  - Career quests (7 Dec 2026): `quests.js "seeds" "c.k c.k …" [MAX]` arms each quest in turn on the road (no main
    screen) and runs it till done or failed (or MAX s past its limit): DONE/FAIL, why, time, its figure (env `SK=1` fires
    the skills when ready, `SK=2` the same but on a camera quest only with a camera coming; `TR=1` on a fail the last log
    entries and the seconds spent per stars/cooldown/side-track state and road kind; `CFG`). `chapter.js OUT [seed]`
    (env `W`, `H`; `ONLY=1` the chapter screen alone) takes stills of the chapter screen (fresh, part done, the boss open,
    chapter 3, all beaten), the career tile with the boss, real clicks (Career, a stop picked and its PLAY, the card's
    buttons, the boss picked and its RACE), the quest HUD, banner, the wanted car's tag and the cards, printing what each
    did (since the route, 8 Dec 2026: a tap on a stop picks it, the strip's button plays it).
  - Circuits (7 Dec 2026, later): `track.js OUT [seed] [c.k] [SECS]` (env `W`, `H`, `NOSHOT=1`, `LOG=N` the state every
    N s, `CAMLOG=1` the speed at each camera, `SK=1` skills when ready, `SK=2` on a camera quest only with a camera
    within 700 px, `CFG`) opens the chapter screen, clicks the quest's row, waits for READY, clicks START, the countdown,
    laps till done or failed, the card, Again if failed, then Chapter: the road put back and driving on. Stills of each
    step.
- **Forks and O's** (7 Dec 2026, latest; in `tests/roads/`, Node):
  - `gen.js "seeds" [s_far]` lays a long road on each seed and lists the forks (kind, dirt, side, an eye's shape, branch
    and eye lengths) and O's (size, crossing angle and gap), totals by kind, the seconds of driving per fork and per O
    (estimated from each point's stage speed) and why the rest weren't laid (`JN.why`); since v3 also each seed's lots
    (`pads`), a Y's tunnel on your road (`thru`, its length) and a histogram of the road's bends by how far they turn
    (`bends`). 4 seeds × 120,000 px: v3 31 forks (18 Y, 13 eyes; 14 on dirt; 7 Y's through a tunnel), 11 O's, a fork every
    ~45 s, an O every ~126 s, 58 lots (57 before); v2 22 forks, 10 O's, a fork every ~61 s, an O every ~135 s.
  - `shots.js SEED OUT` (env `KIND` loop|fork|eye|y, `N`, `END` 0 the split, 1 an eye's rejoin, `DIRT=1` forks on dirt
    only, `CLS` an O's size, `AT` "offsets from the crossing / into the fork from that end", `PASS` U|L, `DPR`, `TRAF=1`
    traffic on, `DRIVE=secs` the AI drives on from 700 px before, `THRU=1|0` only Y's with / without your road through a
    tunnel, `CFG`) stills, the car held there (`Z` does nothing: `updateCamera` sets the zoom).
  - `forkdrive.js "seeds" [N] [FROM]` (env `KIND` eye|y): the AI through each of the first N forks with traffic (police
    off), till past a Y's split or an eye's rejoin: car and wall hits (each wall hit where, from the nearest nose), put
    back (lost up a branch, stuck), traffic bumps, branch cars in and out, the longest wait at a line, cars stood at a red,
    the closest to a nose. A Y with your road through a tunnel (`y-thru`) runs till 100 px past the tunnel's far end. v2,
    18 forks on 6 roads (7 eyes, 11 Y; most on dirt): 0 of everything, closest 25 px. v3, 24 forks (6 through a tunnel):
    0 car or wall hits, 0 lost, 0 stuck, 0 bumps.
  - `forkwatch.js "seeds" [N] [SECS] [AT]` (env `KIND`, `END`, `UP=s` a car going in at that end (up to the split, down
    to an eye's rejoin) put 450 px before it every s, `LOG=1` stalls, stood cars, red-light runs and bumps with where):
    your car parked on the shoulder away from the branch AT px out from an end (held there every frame, since with the AI
    off it still drives to its target speed, and ghosted, since stood on the shoulder it pokes onto the asphalt and cars
    keeping to their edge pressed into it), the traffic left to it; also the lights: cars stopped at a red (and the
    longest), cars over a line on red (`runs`), how often each end gave the branch green (`cyc`). The test road is made
    200,000 px on, so the traffic's own cars spawn spread far: `UP` brings them to the fork, and `END=1` wants AT small
    (250: past it they're dropped behind you before the rejoin). v2, after the fixes below: `UP=6`, 8 splits × 90 s: 0 red
    runs, 0 bumps, waits at a branch's line up to ~25 s (a car out across the other lane, with a car coming every 6 s);
    `END=1 UP=5` AT 250, 6 rejoins (3 on the right): 0 of everything.
    It found three jams, fixed 7 Dec 2026: an eye's far end resting on green while you were far (cars on the branch
    waited there for ever: `far` 2,600 → 6,000); a branch car's s and lat read off the wrong bit of your road (a stale
    nearest point: never off the branch, blocking the turn: now `nearestGrid` each frame); a car turning onto a left
    branch and a car coming down meeting nose to nose in the mouth (judged by your road's s and lat: now by where they
    are, and `jnTurning`). Later the same day, a car out of a right-hand branch at a rejoin waiting ~35 s on its green for
    the cars going down in their own lane (now skipped, see the lights).
  - `island.js "seeds"`: your car slid into the island's rail on your road just past each nose (the first 3 forks, both
    ends of an eye): it must stay on your road, never counted as up the branch (39 of 39). `lost.js "seeds"`: your car
    put up the branch at each end: it must be put back after 0.35 s (13 of 13; at a rejoin it's put 40 points back, or
    it's through the mouth and on your road before it counts).
  - `clip.js SEED OUT SECS` (env `KIND` fork|eye|y|loop, `CLS`, `N`, `FROM`, `PASS`, `THRU=1|0`, `FPS`, `W`, `H`, `DPR`, `CFG`) JPEG
    frames of the AI driving through one; `ffmpeg -framerate 30 -i OUT/f%04d.jpg -pix_fmt yuv420p OUT.mp4`.
  - `D.trafAt(s, dir)` puts a car of the traffic on your road at s; `D.place(s, lat, v)` your car (reset `D.STUCK.me.s =
    null` after holding it still, or the stuck reset fires). Hooks: `jnEndAt`, `jnEndGeo`, `JNL`, `JNS`, `jnPh`, `jnOnBr`,
    `jnEndTo`, `jnLights`, `BR`, `BRK`, `brItems`.
  - v3 (8 Dec 2026): `island.js` 57 of 57, `lost.js` 19 of 19; `forkwatch.js` splits: 0 red runs, 0 bumps, 0 stalls; the
    dirt ones have no lights, waits at their give-way at most 6.3 s. (`END=1` at the rejoins passed no cars on the v3 roads:
    nothing there was exercised.)
  - Long drives (`drivehits.js "1 2 3 4" 200`): v3 330 px/s, 2 wall hits (0 big), 2 car hits (1 big); v2 311 px/s, 3 wall hits (0 big), 4 car hits (0 big); v1 321 px/s, 3 (1),
    5 (3); 301, 3 (1), 5 (2) with `D.JN.off = true` (the roads differ, so noise). `setQ` takes a quality (1 is normal),
    not a tier: `setQ(0)` makes the view infinitely tall and the road generator never stops.
- **Lots' looks** (8 Dec 2026; `tests/lots/look.js SEED OUT [kinds] [AT]`, Node; env `W`, `H`, `DPR`, `TRAF=1`, `PORT`):
  lists every lot ahead (s, `pd.st`, PA) and, for each kind (0 Tarmac, 1 Offroad, 2 Sakura, 3 the bridge's parking area),
  holds your car AT px past the first one's middle (a PA: 0.7 of the way out to it) and takes a still, with the bake
  counters (`D.bakes`). It visits them in order up the road (the road behind is dropped). On an older build it reads
  the area off the road instead of `pd.st`. Checked: seeds 3 and 5 at 412×868 and 360×640; `lotcars.js` with `STOP=1`
  (seeds 1, 5): 0 touches of a parked racer; `stoptap.js` (seeds 1, 5, R 2): 9 of 9 Stops pulled in; no page errors.
- **Fuel and gas stations** (8 Dec 2026; `tests/fuel/gas.js`, Node; env `W`, `H`, `PORT`):
  - `gen SEED,SEED…` lays 120,000 px of road on each seed and lists the stations (s, stage `t`/`s`, side), the gaps
    between them and why the rest weren't laid (`g:…`).
  - `stop SEED OUT N` puts the car 1,500 px before the Nth station with 0.3 of a tank and ¥20,000 and logs the stop
    (state, speed, tank, cash) to back on the road (`SHOTS=1` stills, `TRAF=0` no traffic, `LVL`, `CASH`).
  - `limp SEED` an empty tank 3,000 px before a station: the crawl's top speed and slide, the stop and the fill.
  - `drivehits.js` takes env `X`, a JS expression against `D` printed at the end of each seed, e.g.
    `X='D.FUEL.n'` with cfg `D.TEST.noFuel = false; D.FUEL.lvl = 0.52;`.
- **Tuning** (8 Dec 2026; `tests/tune/`, Node; env `PORT`; **out of date**: Tuning was removed 11 Dec 2026):
  - `shots.js OUT` (env `W`, `H`, `DPR`): stills of the main screen, a real click on the Tuning tile, the parts page,
    tags picked and stages clicked (`fitTo(tag, option)`: Engine Race, Turbo Sport, Tyres Pro, Gearbox Street), a finger
    held on Suspension's Race, Engine back to Sport, the looks (Paint Midnight, Rims Gold, Wing GT wing, Underglow Cyan),
    Enter, the car pulling out (its state every 0.5 s) and two close-ups round it on the road; then Enter after a click
    on a stage (it must drive off, nothing fitted again) and Esc (home).
    Checked at 412×868 and 360×640, no page errors.
  - `race.js`: stock against every part at Pro (from the save): `myRacer`, the verdicts against five racers, `TUNE`'s
    factors, a race against racer 2 for 90 s, the lab and after it.
  - `tests/live/menu.js` stops at its first click on "Main screen…" (a timeout): Continue opens the chapter screen since 7
    Dec 2026 and the script predates it. The build before Tuning fails the same way; it needs bringing up to date.
    `tests/live/track.js` is out of date the same way since the mountain route (8 Dec 2026): it clicks a quest's row and
    waits for START, but a tap on a stop only picks it now (its PLAY in the strip plays it). Through the hooks instead:
    `menuOpen('chap')`, `advance(2)` (parked first, or `menuPark` takes the circuit back), `trkLoad(c, k)`, `trkGo()`.
- **Hills** (9 Dec 2026; `tests/hills/`, Node; env `PORT`):
  - `gen.js "seeds" [s_far]` lays the road on each seed and lists the hills (kind, s, height, grades, side), totals by
    kind, seconds of driving per hill, hills a minute (and a minute off the bridge), the side tracks laid (`SPUR.n`) and
    why the rest weren't (`HILL.why`). `CFG="D.HILL.off=true"` for the road without them.
  - `jumps.js "seeds" [N] [FROM]` (env `KIND` jump|hill|dip, `TRAF=0`, `CFG`): the car put FROM px before each of the
    first N hills of a kind, the AI driving over it: km/h at its start, top and end, the camera's zoom, time / height /
    distance in the air, the landing's impact, the slide at the lip, car and wall hits (`wallAt`: where, from the crest),
    stuck resets.
  - `shots.js SEED OUT` (env `W`, `H`, `DPR`, `KIND`, `N`, `ID` a hill's id, `AT` offsets from the top, `TRAF=1`, `DRIVE`
    secs from 700 px before with a still every `STEP`, `CFG`): stills; with `DRIVE`, `OUT/xy.json` has the car's place on
    the screen each frame (canvas px: × the screenshot's width / the canvas's), for cropping a clip round it.
- **One finger** (11 Dec 2026; `tests/one/run.js "seeds" SECS [policy]`, Node; env `PORT`, `W`, `H`, `CFG`, `LOG=1` the
  1.6 s before each crash (your lat, the line, held, speed, target, cap, slip, the three nearest cars), `X` a JS
  expression against `D` printed at the end). It loads `?one=1`, takes the main screen away and plays: `none` never
  holds, `bot` a simple player (out to pass a slow car when the other lane looks clear long enough, back once by; on
  the bridge to the lane with the most room), `always` holds all the time. Per seed: px/s, km, crashes (why, km/h, the
  car hit), passes, near and head-on misses, cash a minute, live cars within 1,500 px, the share of time held, ms a
  frame, busts, illegal passes and how many were seen, `HUNT.n`. Again is pressed after each card.
  - `"1 2 3 4" 120 bot`, before the reviews' fixes: 224–294 px/s, 1 crash in 8 minutes (seed 4 at 82 km/h: the bot
    let go beside a car), 20–51 passes, 4–7 near misses and 0–2 head-on a run, ¥819–1,618 a minute, 9–13 live cars
    within 1,500 px (6.7–7.7 at 1× traffic), held 12–21% of the time, 1.9–2.2 ms a frame; a racer met in each run (the
    bot never passed it), 0–4 illegal passes, 1 seen in two of them. After them (published): 221–246 px/s, 3 crashes
    in 8 minutes (19, 38 and 79 km/h; the two traced were the bot letting go beside a car, once beside a queue stood
    at a red light, which the stuck reset no longer jumps), 16–23 passes, 4–8 near and 0–3 head-on, ¥970–1,863 a
    minute, 8.5–14.8 live cars, held 12–26%, 1.9–2.7 ms; one racer chase (not won), 0–1 illegal passes. No page errors.
    Not repeatable to the frame: the same seed's crashes move with the run's length.
  - Before braking was fixed (`brkV`): the AI rear-ended a car at 28 km/h, sliding with the brakes barely biting.
  - **Reviews** (two separate agents; the first proved on a copy with a planted slip, `Math.max` for `Math.min` on the
    combo in `oneMeet`, which it found first). Fixed the same day:
    - a racer's look (and wing) stuck to its slot of the traffic, so a later car was drawn as the racer
      (`dropTraffic` now clears `tc.art`);
    - a racer that got in front of you (through you under Ghost) chased for ever: no fuel stops, no new racer (now
      it's ahead again past `HUNTK.back` 120 px);
    - a stale closest pass (`tc.minD`) giving fake near misses for a car that never came close;
    - the main screen laying 18,000 px of road looking for a lot to park in (none in one finger), spreading the
      traffic thin (`menuPark` returns at once);
    - the stuck reset teleporting you past a queue at a red light, scoring a pass for each car (queued behind a car is
      "still" in a run);
    - the night-shift card coming up over a live run (the run waits under it, and the hold's off);
    - Again after a crash on a station's lane or a shortcut kept driving the old path (`oneAgain` calls `sdDrop`);
    - "More are coming: 2 stars" after an escape in a run ("Keep going");
    - a car turning up a branch scored as passed (`jnOnBr`);
    - the first racer painting all 24 racers' cars in one frame;
    - a fork branch's centre line following your road's zones (double all along).
    Checked headless after: the racer through you goes back to ahead, then chases again when passed and is lost at
    100 m; its slot comes back plain; the run's distance and clock stand still under the card (a held Space moves
    nothing) and go on after Collect; the road ahead under the main screen 8,145 px (the usual), not 18,000 more.
  - The racer, chases forced (the car put past it), seeds 1–4: the bot is caught in most (one got to 1,248 of 1,333 px;
    one won on the bridge). The police with `CFG='D.NPK.copP=1'`: chases start, ★1–2, a bust at 14 s, a crash at 4 s.
  - Stills (`/tmp` scratch scripts, not kept): the main screen at 412×868 and 360×640 (fresh, with a best), the hint, a
    no-passing zone, holding out, the pops, the racer ahead and hunting with its gap stroke, the card. A 24 s clip from
    START through Tarmac onto the bridge. No page errors.
  - The old game's regressions (no `?one=1`): `drivehits.js "1 2 3 4" 200` 330 px/s, drift 47%, wall 2 (1 big), car 4
    (2 big), bridge 566 px/s; `forkdrive.js "1 2 3" 2` 6 forks, 0 of everything; `STOP=1 lotcars.js "1 5"` 0 touches;
    `stoptap.js "1 5" 150 "2"` 7 of 7 Stops pulled in.
- **The juice** (11 Dec 2026; `tests/juice/juice.js "seeds" [N]`, Node; env `PORT`): loads `?one=1`, takes the main
  screen away and stages N head-on misses (a car coming put ahead in the other lane, the line held 12 px clear of it),
  then a close pass (a slow car going your way, passed 12 px clear), then a wreck (held out into a car coming). Per
  miss: the hit-stop (its pace and real s), the punch, the shake, sparks, buzzes, the combo and fever, the word; then the
  words in order and repeats, when fever came, the rush's top; for the wreck: the freeze, the slowest pace after it, the
  spin (rad turned in the first game second), glass and parts thrown, real s till the card, whether the stuck reset
  moved the car under the card, the chain under it (`chainUnder`, must be 0); after Again, the wreck's state cleared and
  the combo back to 1.
  - `"1 2 3" 6`: 15 of 18 staged misses met (the rest went wide of the staging). Each: the world at 0.05 for 0.17 real s
    (0.13 for a close pass; 0.37–0.62 when two came in one go), punch 1.06–1.1, shake 0.41 / 0.61, 16 / 28 sparks, one
    buzz (two for a double). Fever from the third head-on (combo 5–6), 6–14 s of it. Five or six words a road, 0 repeats.
    The wreck: frozen 0.18 real s, the world down to 0.12 coming out of it (then 0.25), spun 5–8 rad in the first game
    second, 50–100 bits of glass and parts out, the card at 1.92 real s (2.07 before the review's clock fix), no
    stuck-reset jump under it, all cleared by Again. No page errors.
  - Cost (`tests/one/run.js "1 2 3 4" 90 bot`, the bot playing): 2.0–3.0 ms a frame with the juice, 1.8–2.3 with
    `CFG='D.TEST.noJuice = true'` (about 0.3–0.7 ms more; SwiftShader); the rush at its top (1.0) in every run, 2–5
    near misses a run, fever 0–8 s; one crash (53 km/h) in 6 minutes, one without the juice (20 km/h): the runs differ.
  - Stills (`/tmp` scratch, not kept) at 412×868 and 360×640: a head-on miss, a close pass, fever, the rush on the
    bridge, WRECKED, the card; a 24 s clip (six head-on misses into fever, a wreck, then the bridge).
  - **A review** (a separate agent, proved first on a copy with `JUICE.want` never cleared in `juiceCrash`, which it
    found: the wreck going off every frame, the world frozen, the phone buzzing non-stop). Fixed the same day:
    - the run's card and the juice's clocks counted real time with a floor on the pace (0.2, 0.04) that the crash's
      freeze (0.0125) is under, so the card came ~0.15 s late (now `dt / max(1e-3, SLOW.k)`);
    - Again left the wreck's glass, parts, flash, punch and lines (`oneAgain` clears them all);
    - fire kept pouring out of the wreck after a crash in fever (fire only in a live run; the crash drains the fever
      under its flash);
    - the lamp smears took the sakura's canopy lights and bulbs, which the moths skip (now the same);
    - on an O's bridge the smears and debris weren't drawn by level (`drawJuiceHigh` in each level's pass, cars by
      `jnDrawn`, debris by its `lv`, lamps under the deck once).
    Found after, in the clip: the wreck spinning out under WRECKED scored drift points (its slide flipping side to side
    raised the combo too), so the next run started in fever on the old chain; now `scoreUpdate` scores no drift once a
    run's over (`juice.js` prints `chainUnder`: 0, and the combo back to 1 after Again).
    Not fixed: the juice's sparks fill the game's `sparks` up to 130–150, where `emitSpark` stops at 80, so for ~0.6 s
    after a near miss or a crash a wall scrape's own sparks can be dropped. Checked after: `juice.js "1 2 3" 6` as
    above; an O (seed 3, `mid`) driven under at full rush and fever: the deck over the car's trail, no page errors.
  - The old game's regressions (no `?one=1`, the juice off; the shared code changed: `update`'s pace, `onCarHit`'s
    order, `drive`, the stuck reset, `drawSparks`): `drivehits.js "1 2 3 4" 200` 332 px/s, drift 45%, wall 4 (1 big),
    car 6 (1 big), bridge 551 px/s; `forkdrive.js "1 2 3" 2` 6 forks, 0 of everything; `STOP=1 lotcars.js "1 5"` 0
    touches; `stoptap.js "1 5" 150 "2"` 8 of 8 Stops pulled in.
- **Old build side by side:** serve `git show HEAD:index.html` (or any older commit) from another folder with symlinks
  to `assets` and `assets_night`, on port 8766, and pass `PORT=8766`.
- **This machine has 2 cores.** `PAR=8` oversubscribes it, and the AI lab evolves on a real-time budget, so CPU load
  changes the genes: the same config can differ by about ±20 px/s between runs. Repeat, or compare configs in one run.
- **Reference numbers** (12 seeds of 28 s each on the bridge):
  - 4 Dec 2026, with the free lane: about 609 px/s (~164 km/h) average, 0 wall hits, 1 car hit. Without the free lane
    the same build did about 521 px/s with walls of four cars across all lanes many times a run.
  - 3 Dec 2026, with 16 cars: about 534 px/s (~144 km/h) average, about 1 wall hit and 0 car hits.
  - On an empty bridge: about 640 px/s (~174 km/h).
  - The version Artem first complained about did about 357 px/s (96 km/h) and got stuck behind cars a lot.
  - After "both lanes are the AI's" (4 Dec 2026, later): 581–623 px/s and 0–1 car hits in four runs, the same as before.
- **Reference numbers on mountain roads** (`mtrun.sh`, 16 seeds of 70 s):
  - 4 Dec 2026, both lanes the AI's: about 280 px/s, following 10% of the time (almost all `onc`), on the left half
    29%, no big hits (3 bumps at walking pace in stop-and-go traffic, impact 27–34).
  - Before it: about 237 px/s, following 11%, left half 23%, 4 hits.
- **Flaky tests:** headless runs aren't fully repeatable, and police chases skip lots now and then. A soak run with
  "no lot" in one round isn't automatically a bug; check `CP.why`.

## Working with Artem

- 19, from Israel, Russian speaker. Writes quick casual English with typos.
- Keep replies **direct, friendly and short, in bullets**, and use plain words. Explain in simple Russian if he asks.
- **Publishing:**
  - **Publish every update straight away** so he can play it (Artem, 4 Dec 2026: "always send the updates game
    version so i can play"). No need to wait for "play".
  - Still show him what changed: screenshots or a short clip (`vid.py` → mp4), plus a few bullets.
- **Git:** always push straight to `main` (Artem, 4 Dec 2026). No side branches, no pull requests.
- **Downloads:** "Show me first". Ask before downloading anything.
- **Gemini** makes the art and he has only 3 Gemini accounts, so save their limits. Batch the image requests and reuse
  what exists.
- **The economy:** don't write or extend the economy and upgrade algorithms (prices, rates, rebirth, shop); he plans to
  change about 90% of them. Show his numbers, don't invent new money rules.
- **Design:**
  - Every design must have **its own distinct look**, not one recognisable as AI-made. He has said Claude's designs all
    look alike.
  - Avoid generic dashboards and SaaS cards; build on the ink-and-seal identity.
  - Keep things minimal and easy to understand.
- **Cars must not look like real, recognisable cars.** Cartoon style, "don't make them ugly". The pick screen says
  "All cars and drivers are made up".
- He tests on his phone (the artifact link), so check layouts at phone sizes (412×868 and 360×640).
- **Two UI looks, each in its place.**
  - **On the road** (the HUD, banners, cards, the lot question, the pick screen, the skill row): the ink-and-seal look
    (`INK`, Dela for Latin and numbers, Yuji for kanji, seals in vermilion and gold; see **HUD style**).
  - **The main screen's pages** (home, the chapter screen, Tuning, a circuit's load screen): plain black, Dela in
    capitals, slanted road-paint bars (`menuBar`), the game's cars and Gemini's photos. No ink, no kanji. That was his
    "no japanes style".
- **Lessons from his feedback** (all in **How the design got here**):
  - A list of rows reads as a generic app. He wants a picture to play with (the mountain route, the car with callouts).
  - Show him 2–4 concepts with previews before building a screen; he picks.
  - For Gemini, ask what he liked first, and never turn a picture's details into rules (Gemini copies them literally:
    the pastel "kawaii" icons with blobs in every corner). Icons: at most 3 colours, cartoon but not childish, like art.
  - Roads: no zig-zags or tiny switchbacks; long curves, with gentle 20–60° bends among the hairpins.
  - Things in the world small and only where they make sense (animals only on the asphalt, gone the moment they're
    off it; roadblocks never off the road).
  - Don't repeat the same animation every time ("brainrotting"): give it several looks and rotate them.
  - He wants the AI fast and brave: "like a Karen" got it about twice the speed on the bridge, and "so pussy with
    traffic" got it both lanes, minding cars coming only when they're close.

## How the design got here (his decisions)

- **Start.** It began as a forest canyon with only the car and the map.
  - He picked hold-anywhere-to-drift, satisfying effects (leaves, skid marks, smoke and sparks, nature reacting) and
    an endless road with red-white curbs and drift circles.
  - He wanted the camera far away (about 3× the first version's distance).
- **Roads.** Japanese mountain passes with long curves. He dislikes zig-zag switchbacks and tiny zig-zags, and wants
  only a few leaves on the road.
- **Look.** A night touge: dark road under street lamps. Simple, not a lot of objects, but not empty: random buildings
  now and then.
- **AI.** Only the AI, no separate "PRO" driver. It drifts 24/7 and learns by itself.
- **Areas.**
  - Whole alternating stages.
  - The night harbor was rejected ("that's terrible"); sakura was picked instead.
  - The city and the rally jumps were dropped.
  - Then the highway bridge was added: 4 lanes each way, a wall in the middle, the sea at night below.
- **Gameplay.** A "player decisions" mechanic (slow-motion choices at speed cameras) was tried and removed. Police and
  traffic got fixed instead.
- **Economy.**
  - Incremental direction: the parking lots became checkpoints.
  - The shop was tried, then switched off ("racers only for now").
  - Racers have bets, races are 5 areas and first to 3, and 10 drift points = ¥1.
  - He wanted 20+ rival cars with their own tuning; there are 24 now.
- **Highway.**
  - It started with "tons of traffic", which was later reduced to 16 cars on our side.
  - He said the AI drove "like a Karen", so its speed was roughly doubled.
- **Racer pick screen.** Redesigned on 3 Dec 2026 to be "understandable, addictive, cool and minimal".
- **4 Dec 2026, his 10-point list:** keep traffic, police and racers on the road; no car parking on a racer; no traffic
  for the first 10 s of a race; police feel the dirt; the horn and traffic making way (and the AI understanding it);
  different driving styles; a more confident AI; one lane always free on the highway, moving with each pass; areas won
  by whoever is over the line first; effects so the world feels alive.
- **Gemini art, 4 Dec 2026.** He picked the animals sheet and the horn sticker with three curved lines.
- **4 Dec 2026, after playing it:** animals much smaller ("something small so the world won't feel unalive") and gone
  the moment they're off the road; the racers' stats with the numbers written; the beep smaller and animated; while
  racing, a bar up the right side with the metres to the racer, and their icon and name over their car.
- **4 Dec 2026, later:** "the car is so pussy with traffic… both lines for the AI is his lines and he wont be scarred
  to drive on the opposite direction line." So the AI only minds cars coming the other way when they're close, and only
  steadies itself for a car right by it.
- **4 Dec 2026, the lot question:** "every time there's a parking lot ask on the bottom of the screen without any
  background color… if he want to stop here and just a stop continue buttons on the bottom. use the ui from gemini."
- **4 Dec 2026, after playing it:** a pile-up in sakura ("maybe the cars need fixed ai"), "i click on stop and it doesnt
  stop", a stuck reset (10 m on after 2 s) for his car and the racer's, and a bottom-right switch to stop the lot
  question (off: never ask, always continue).
- **4 Dec 2026, upgrades:** "like legend slime" for speed, handling, drifting, launch and nitro, in "another style for
  this section" that still matches the game; every upgrade to level 10,000. Built (a lacquer-tray Tune panel), then
  **removed the same day**: "remove the tune section completly. but the nitro thing leave it alone." (The code is in
  git history, commit c5dd56f, if it's wanted back.)
- **4 Dec 2026, skills:** "the player cant be controlled by player at all but the player can control the skills": 25
  skills, nitro one of them, only 5 of the 25 in use at a time. Claude suggested 100; he wanted gameplay ones ("not the
  combos etc") and gave his first five: "1: … make the ai drive super aggressivly, risky and will try its the fastest
  for the next 10sec. 2: … u cant get hit by a car for the next 3s. 3: Nitro: … 3sec +90% launch, +50% top speed. 4:
  Slipstream: tucks in behind the car ahead, then shoots past. for 10sec. 5: Rocket Start: full speed right away after
  any stop for 5sec." Built as the skill bar; hold-to-drift removed. He asked for more suggestions of this type.
- **4 Dec 2026, nine more skills:** from Claude's 20 suggestions he picked "1 2 3 7 8 10 13 14 17 with tons of effects and
  animations and visible all. also the skill buttons make them as squares with curved corners and icons instead of the
  chinnese characters. we need icons and the ui and effect and animation for gemini generations images": Part the Road,
  Bullet Time, Smoke Screen, Perfect Line, Sticky Tyres, Shortcut, Empty Road, Overdrive, Decoy. Built with code-drawn
  effects and icons, all 14 on a bar of rounded tiles; Gemini prompts written (`art/gemini/prompts_skills.md`). He
  asked for the prompts in the chat, made the three sheets in Gemini and sent them: the icons, the tiles and the effect
  frames are in the game now. Then he sent a picture of a cute pastel game icon (a puffy pink rounded-square
  character with a small number in its corner) and asked for prompts to make the sheet look like that, written out in
  full so he needn't attach the picture: Claude wrote two (icons and tiles in a soft "kawaii" sticker style, pastel
  candy colours, a thick white sticker border, tiny faces on the objects but not on cars or arrows, the same 4 × 4 and
  2 × 2 grids on #00FF00, the bottom-right corner of each icon left empty for a number the game draws). Waiting for
  the sheets; `tools/cut_skills.py` cuts them as before (the icons' faces and colours change, not the grid).
  **He rejected both results** ("lol wth is this icons", "and wth is this?..."): faces on everything looked babyish,
  the "leave the corner empty" line made Gemini paint blobs in every corner, and pastel candy tiles don't fit the night
  road. His direction since (4 Dec 2026): **"super minimalistic understandable icons that will have the same idea of
  ui, and have max 3 colors rule, not childish but cartoon style, and look like art."** So: the HUD's three colours
  only (paper, shu, gold), flat, no faces, no shading, one idea per icon, crest-like; the black lacquer tiles stay.
  Lesson: don't describe a picture's details to Gemini as rules (it copies them literally); ask what he liked first.
  The flat set came out "sharp"; then he asked for "a square that look like roblox logo but with curved corners and on
  it the icons in art design that will fill the whole square", then "make it look like it was drawing": the
  hand-drawn tiles (`tiles_art_v1`). He kept 4, 5, 6, 8, 10, 11, 13, 14 (6, 8 and 13 "ideal") and had 1, 2, 3, 7, 9
  and 12 redrawn the way 6, 8 and 13 are (one big drawing filling the tile): `tiles_art_v2`, "Yep thats it". Last
  step, his: "like somebody draw it with карандаши" (coloured pencils, "with holes"): done in code by the cutter, so
  no Gemini tries were spent and the drawings stay as he picked them. The tiles are the whole buttons now. After
  playing it: "make the icons smaller and opacity 0.8", then a screenshot with the left edge circled: "Put the skills
  right here and dont forget its only 5 skills out of the whole skills we have": a column of five at the left. Then
  "2 times smaller buttons", then "set the buttons to its old position and make the button 1.5 of its current size"
  (asked which: the foot of the screen): a row of five at the foot, 33 u; then "Bottom left side".
- **4 Dec 2026, up the middle:** "Make the druver ai sometimes see the opportunity to drive like in the line itself if
  theres a traffic in ur line and the opposite line too": the AI now and then threads between a car ahead and one
  coming, along the centre line, while they keep to their edges (`SPLIT`).
- **5 Dec 2026, main screen:** "we should make a carier and like a main screen about like continue the carier mode in
  the left side of the main screen like 4 height x 2 width with % of complete of it, then on the right side theres 2
  modes one in the top on on the bottom with 2x2 size and idk what modes should it be maybe one of it will be the
  upgrades thing for our car like tuning but the other one idk". Asked, he picked: the % is racers beaten (of 24); the
  Tuning tile locked ("Soon") for now; the other mode a Police chase (an endless run: how long you last, how many
  escapes).
  Built first in the HUD's ink and seals over the dimmed road; his answer: "no japanes style and black background and
  not the gameplay as background". So the main screen alone has its own look (black, road slabs, the game's cars,
  slanted bars); the HUD, the chase clock and the busted card stay in ink. He liked it ("it looks good as concept") and
  asked for a prompt for Gemini to make a better UI in that style (`art/gemini/prompts_menu.md`); Gemini made three
  photo tiles and he sent them with "this": they're the tiles now (`tools/cut_menu.py`), the words and bars on top
  unchanged. They're photoreal, unlike the game's cartoon cars (and the white car looks a little like a real rally car).
  Then: "now we need anomations and effects when clicking on it and when clicked on it start the car not just already
  driving in the middle, show it like it was parked in a parking lot. make animations of the texts, bar etc. remove this
  line under the canyon drift text, make the text animated": the animations and the parked start above.
- **5 Dec 2026, the police, harder:** "dont zoom the picture when click on it. on the police chase make the gameplay
  more complicated, add helicopter sometimes, backups, огрождения, шипы, and the hardest one is that in the offroad or
  forest or sakura or bridge there will be like a little road to the side where will be dark and u can hide there. when
  u lost the cops u will have the system kile in the nfsmw05 hide system u will need to find the dark road to the side
  and hide there if theres no helipocter. more stars more hide time timer… also make rare shortcuts in the map like in
  the old nfs". Built: the tap without zoom, the side tracks (hide, cut, bay), the cooldown and hiding, backup,
  roadblocks with a gap, spike strips, shredded tyres and the helicopter, all drawn in code. He asked for a prompt he
  can give another Claude to make Gemini art for them (the helicopter, barriers, spike strip, patrol car).
  He sent Gemini's sheet back the same day: the helicopter's body, its rotor, a barrier and a spike strip on green
  (`art/gemini/police/police_sheet.webp`). They're in the game now (`tools/cut_police.py`); the code-drawn ones stay as
  the fallback. Gemini drew the barrier from its front, not from above, so only its striped board is used (drawn whole
  it was a thin stick from above).
- **5 Dec 2026, after playing it:** "LOOK THE SPIKES, BARRIERS IS PLACED BAD AND GO OFF THE MAP, FIX THIS, ASLO, THE AI
  CANT UNDERTAND WHAT TO BREAK THE BARRIER OR THE SPIKES, MAKE HIM UNDERTAND. ALSO ADD ZOOMING IN EFFECTS SOMETIMES…
  INTO THE FIRST POLICEMAN… SAME ABOUT THE HELICOPTER OR SOMETHING IMPORTAND ANOTHER. ALSO IN CHASES I FEEL LIKE THE AI
  NEED MORE KNOWLADGE AT SOME SITUATIONS… ALSO WHEN BUSTED THEN MAKE SOME CUTSCENE OR SOMETHING." Built: roadblocks on
  the asphalt only, the spikes' gap by the patrol car with a barrier to ram across the rest (the driver rams it), lone
  strips seen from further, the close-ups (chase, helicopter, roadblock, spike strip, spotted), the busted cutscene,
  and the driver's chase knowledge (`CHK`).
- **6 Dec 2026, after playing it:** "good but we need some different kind of animations not just 1, cuz everytime doing
  the same animation is like brainrotting": five looks for the close-ups (frame, speed lines, iris, manga inset, jump
  cuts) and three for the busted one, a different one each time. Then: "the cars in lots theyre invisible and u can
  drift on them, not good. they needs to be with hitboxes": the parked racers are solid, and pull-outs go round them.
- **7 Dec 2026, the career:** "we need to make the career mode more interesting, more kinds of tasks, races, missions,
  bounties etc, it will have like bunch of quests before every boss." Asked, he picked: 6 chapters of 4 racers (the 4th
  the boss); drift and speed, police and bounty quests; quests only open the boss (no new money); a chapter screen
  behind Career. Built: see **Career chapters and quests**.
- **7 Dec 2026, circuits:** "make it more undertsnadable, add some racing tracks for cameras, drifts points… for drift
  make a drift made track that will be loop. for camera, make racng track that will load, it will be a speed track but
  have turn but not so aggressive. bounty is a normal map nothing changes": the DRIFT LOOP and the SPEED RING, a load
  screen with the map and the goal in plain words, the countdown, laps and a map on the road (see **Circuits**).
- **7 Dec 2026, forks and O's:** "we need not just a straight road, we need a road that can split into 2 different roads,
  with !!PERFECT!! cut on roads so it will be look like it didnt cut the roads… + we need kind of bridges like a "O" road
  that will pass the road from top meanwhile theres a road on the bottom u already passed, so it must be ideal too with
  shadows, and just everything!!! … plan the roads with no bugs like its a startup product!" Asked, he picked: at a fork
  the AI picks (your road goes on; the other runs off into a tunnel, with traffic on both); Tarmac and Sakura only;
  "Regular" (a fork about every minute, an O every 2–3). Built: see **Forks and O's**.
- **7 Dec 2026, forks and O's v2, after playing them:** "make forks more often, like every minute. also add the splits more
  ofter, make splits in the offroad, make continues in the splits, make the AI also drive to the splits, make the "O" can
  be in defferent sizes, it may be also the continues ofthe track then just come back and use the bridge hope u got it.
  make also the O and the bridge more interesting in game play and cool. add red light and green light for the splits".
  Asked, he picked: both kinds of fork, mixed (an eye that splits and joins again, a Y that splits for good, the AI taking
  either leg); the lights "ONLY for the traffic. the AI dont care about the light"; the bridge "Cinematic + decor" (the
  camera pulling out a little, wind and speed lines, lanterns and banners). Built: see **Forks and O's**.
- **8 Dec 2026, roads v3 and the police after a chase:** "we need more splits, more interesting roads in the splits not
  just straight line or just 1 curve. also i noticed the roads is mostly like a 90deg, 180deg roads, sometimes we need
  like 20deg or like 60deg u got it. also in the offroad theres shouldnt be lights." Then: "when the chase is over, the
  police cars just stop mid road, make them just drive on on normal traffic speed instead", "make the AI will choose
  between the splits 50/50 it will be a random" (the AI had never gone into the tunnel: so half the Y's now put your own
  road through one) and "when the car is hiding from the police… when the car turn off its lights u can see the car good
  tho". Built: gentle bends (`BENDS`), forks every ~45 s, winding Y branches, eyes with planned legs, Y's with your road
  through a tunnel, no lamps or lights on the dirt, the police driving on, the hidden car sinking into the dark.
- **8 Dec 2026, fuel:** "add a conector to the gas station, cuz we gonna need fuel now to
  drive, theres gonna be sometimes in the forest or sakura a gas stations and u gotta fill gas to your car. 1 full tank =
  like 30min of game play and cost around 5k." Asked, he picked: an empty tank **limps on slowly** (crawls at low speed,
  no drifting, to the next station); stopping is **always automatic** (no question; it pulls in whenever the tank's under
  about half); a station is a **short loop off the road** (a connector leaves your road, runs through the forecourt and
  comes back on, like a service area). His numbers: a full tank ≈ 30 minutes, ≈ ¥5,000. Built: see **Fuel and gas
  stations**.
- **8 Dec 2026, lots:** "parkings lots, make for each area its own parking lot with the textures etc". Built in code
  with the game's own textures (no Gemini art spent): Tarmac a worn drifters' lot, Offroad an earth clearing lit by fire
  drums and bulbs, Sakura a shrine forecourt of flagstones with stone lanterns and a red parasol, the bridge's a tidy
  expressway parking area (see **Lots, one look per area**).
- **8 Dec 2026, tuning:** "add tuning". Asked, he picked: parts and looks; free for now; five stages a part. Built as
  a page of the main screen behind the Tuning tile (unlocked): six parts that move your car's power, top speed and grip
  on the racers' 1–10 scale (so the pick screen and the racers' pace read them), and paint, rims, a wing and underglow
  on your car, on the road too (see **Tuning**).
- **8 Dec 2026, speedometer:** "add speedometer in the right bottom corner. minimal, just numbers on the corner":
  the speed in km/h, the number alone (no unit, no dial), bottom right on the skill row's line (`SPD`).
- **8 Dec 2026, the chapter and Tuning screens redone:** he sent screenshots of both lists: "redesign this tho sections i
  dont like the concept of its ui". Offered three concepts each (with previews), he picked the **mountain route** for
  the chapter screen (the quests and racers as stops up a winding road, the boss at the summit, a strip at the foot with
  PLAY / RACE) and the **car with callouts** for Tuning (the car big from above, tags round it with lines to their place on
  it, a selector of stages or looks at the foot). Lesson: lists of rows read as a generic app; he wants a picture to
  play with.
- **9 Dec 2026, hills:** "make the map sometimes visible thats its not flat it may be hills and downhills i hope u
  understood my request." Asked, he picked all three: **feel it** (the camera eases in climbing and out going down, the
  car slower up and faster down, off the ground over sharp crests with its shadow pulling away, landing with sparks and
  a bounce), **see it** (relief shading, a rock cutting up one side, a drop past the rail with smaller, darker trees down
  it, gradient signs) and **blind crests** (the road past a crest dark till you're close, the headlights tipping up).
  Built: see **Hills**.

- **11 Dec 2026, the chapter screen again, then the pivot.** He sent the mountain route: "Make this screen different
  in ui, no this ugly road as progress, minimalistic and your idea I guess. Make 3 different makets". Three were sent
  (a rev-counter gauge, one big card, tiles); instead of picking he changed course: "I don't think carrier mode is a
  good idea for this style of game. We need to make our game as an offline, minimalistic, satisfy, addictive one
  functionality game… something that will depend on the player and it won't be fully automatic driving. But I can't
  think about idea." Of four ideas (hold to drift and let go for a boost, the finger setting the drift's angle,
  tapping each bend's apex, swinging out through traffic) he picked **swing out through traffic**, then: "Remove
  carrier mode screen, police mode screen and tuning. Police and enemies can race you randomly if you lucky and you
  surpassed them in the traffic. Police is also randomly spawned if they catch you doing surpassing in the double lane
  zone… - - - - there u can surpasse legally but in ====== it's illegal… make much more traffic like 4 times more. But
  the tuning remove it at all." Asked, he kept the skills row and fuel with gas stations (not the lots), the bridge
  (weaving its lanes), a crash ending the run (go again), and for the racer: "start driving behind you very aggressive
  and he will try to catch you. If you won and he got 100 metres behind then you earn respect points (don't focus on
  the respect idea for now). The enemy goal is to catch you and make you crash." Built: see **One finger**.
- **11 Dec 2026, the juice.** "Can u to make the game more with effect like it's an ADHD satisfying aggressive driving
  game". Asked, he picked all four effects (near-miss hits: a split-second freeze, shake, sparks, a big word that
  changes each time; the speed rush: speed lines, a camera kick, light streaks; combo fever from ×5: red edges, a fire
  trail, a pumping combo; crash drama: slow motion, the car spun, glass and parts, WRECKED before the card), "Phone
  buzz" for sound (no synthesized sounds) and "Loud". Built: see **The juice**.

## Known issues and ideas

- The juice (11 Dec 2026):
  - **The numbers are mine**, his to change (feel, not money): the hit-stop's length, the shake, the words, fever from
    ×5, the crash's slow motion and the card 1.9 s after it (`JK`). It adds no points or yen.
  - **The buzz** is `navigator.vibrate`: Android only (an iPhone's browser has none for a web page), and it may be
    blocked inside Claude's artifact player (a cross-origin frame); not tried on a phone. Never under webdriver.
  - One finger only: the old game (`?one=0`, Playwright) has none of it.
  - The stage banner can come up beside WRECKED if a stage starts right then. The warm fever tint is skipped at a low
    quality tier (`TIER` 2+); the red edges stay.
  - On a short screen (360×640) the word goes without its "xN COMBO" line when the two won't fit between your car and
    the run's line (the seal at the top shows the combo).
  - The hit-stop slows the world for a moment, so near misses close together run the clock a little slower; a run's
    distance and the police aren't affected otherwise.
  - For ~0.6 s after a near miss or a crash the game's own sparks (a wall scrape, a landing) can be dropped: the juice's
    fill the shared `sparks` past `emitSpark`'s 80.

- One finger (11 Dec 2026):
  - **The numbers are mine, his to change** (economy and feel): pass 200, near miss +1,000, head-on miss 2,500
    (`ONEK`), the police's 35% (`NPK.copP`) and 2 stars, 4× traffic and the bunches, the racer's pace (`HUNTK`). Cash
    now only buys fuel (no lots, no racers to bet on, no shop). No fine or escape bonus in a run.
  - **The racer's chase is hard.** Tuned headless with a simple bot (`tests/one/run.js`'s `bot`, a timid player that
    holds 5–18% of the time): it's caught in most chases, though one got to 1,248 of the 1,333 px. A real player who
    swings out more should do better; ease `HUNTK.catch`, `creep` or `react` if he finds it too hard. The respect points
    for beating it aren't built (his "don't focus on it for now").
  - **The police** see an illegal pass one time in three; with traffic that doesn't make way, a 2-star chase often ends
    in a bust or a crash within ~15 s. They're capped at 2 stars, so no roadblocks or helicopter in one finger.
  - Traffic doesn't change lanes for you or brake for a car swinging out at it: a head-on is yours to avoid. The AI
    still drives its own line in the lane (it drifts the bends), so on tight hairpins a held swing-out can clip the
    centre a little late or early.
  - The hold works on the whole screen but the skill tiles and the main-screen seal (they're DOM buttons on top).
  - The racer's car can be red like yours: look for the seal and name over it.
  - The old game (career, chapter screen, circuits, lots, racers at lots, Police chase mode) is still in the file behind
    `?one=0` and under Playwright, where the older tests use it. It can go once he's sure; `assets/menu_chase.webp` and
    `menu_tune.webp` are unused.
  - No lots means no "Stop at the lot?" and no rival races; the night-shift away pay is still there.
  - A police car bumping you hard enough ends the run as "Crashed" (any car hit of `hit` 40 or more). Leaving a run by
    the seal or Esc doesn't save it as your best. The AI lab (`L`) can't be reached in one finger.

- The police, harder: roadblocks are on mountain roads only (none on the bridge: its lanes, tunnels and parking area
  leave no stretch that fits yet). The helicopter, barriers and spike strips are Gemini's now (the patrol car at a roadblock is the usual police sprite).
  The new police apply to career chases too (Artem didn't say only Police chase mode); one flag would limit them.
  Hiding is the AI's choice, not the player's (he doesn't drive): it takes the next dark place in a cooldown.
  A lone strip with a car coming in the only free half of the road is still driven over now and then (slowly).
  Most busts left come in tight bends (the police are quicker there) or behind a slow car with cars coming both ways.
  The close-ups are drawn on top of whatever HUD is up; the stage banner can show beside the 逮捕 verdict if a stage
  starts right then. The inset panel's crop is the screen's own pixels blown up, so it's soft (more so at a low quality
  tier). On a short screen (360×640) the panel shrinks to a strip when what it shows is near the middle.
  Now and then a chase run's car is boxed in by a patrol car coming the other way within seconds of the start and the
  stuck reset puts it back on (seen in 2 of ~15 headless starts on one road; not repeatable).

- Main screen: a Police chase run pays nothing of its own (no fine, no
  escape bonus; drift still banks): rewards are Artem's economy to decide. Racers beaten before 5 Dec 2026 weren't
  recorded, so an older save starts the career at 0%.

- Career quests: the quests pay nothing (his pick); difficulty is set from headless runs with the AI driving (see the
  numbers there), not from play. The chapter screen has no art of its own (the main screen's look, the racers' cars and
  icons drawn in code). Quests are only picked from the chapter screen (none come up by themselves on the road). A
  career chase (a camera you flashed outside a camera quest) can still be on when a non-police quest starts.

- Forks and O's: the AI drives "your road", and which leg that is at a fork is random (so it takes the side road about
  half the time); it never chooses at the split itself, and a car pushed onto the other leg is put back after 0.35 s.
  The rate (a fork ~every 45 s of driving, an O ~every 126 s) is estimated from each point's stage speed; lots (and a
  fork's own length, 2,000–3,500 px) are what keep it from being more often or more even. The offroad is dark now (no
  street lamps, island lamps or traffic lights): only your headlights, the fireflies and a lot's own lights. A Y's tunnel
  on your road is straight and short (384–504 px). The eye's legs can still come out near-straight on one side (`flat`). No fork or O on the bridge; no O on the dirt. An O that doesn't fit is tried again at
  each feature till `loopWait` (two `rLoop` builds at most each time), and no fork is laid meanwhile: a little generation
  work, the rates above as measured. A Y's tunnel is only its
  mouth (nothing past it is drawn but the roof over it). Traffic waits at a branch's line up to ~18–25 s (a car that just
  missed its green: `Gmin` + amber + all red + its turn; or one out across the other lane in busy traffic: it wants
  `JNK.look` 3.4 s clear), and cars turning across stop the other lane briefly. A car stood on the shoulder by a lane
  (your car can't, but it's how `forkwatch.js` once parked it) gets pressed by cars keeping to their edge. The lights
  are small at the game's zoom (a head is 30 px across). The bridge's banner character is only a few screen px tall.

- Lots' looks: all drawn in code from the game's textures (asphalt, concrete, gravel, the dirt road's earth, the petals);
  no Gemini art. The props (vending machines, lanterns, drums, parasol, tyres, crates, benches) are only drawn, not
  solid, and the drums' fire is baked (it doesn't flicker). A lot at a stage's end takes the stage it ends (past the
  bridge: the next one), so the road out of it can be the next area's.

- Fuel: a full tank's 30 minutes and ¥5,000 are his; the rest are mine and his to change (economy): a new or old save
  starts at 0.55 of a tank; a broke player is topped up to 0.12 on the house; no burn while away, in a Police chase run, on a
  circuit or in the lab; it pulls in at half; the crawl is 120 px/s with no skills. Stations are on Tarmac and Sakura
  only (his words), so an empty tank on the bridge or the dirt crawls till the next Tarmac or Sakura stage (it only
  happens if it couldn't stop from half: a long race, quest or chase). Only your car stops at stations; the parked car
  in a bay is drawn into the ground (not solid; the lane keeps clear of the bays). Lots are about 3% further apart (the
  stations' straights).

- Tuning: removed 11 Dec 2026 (his words); the code is in git history (commit `5114e7f`).

- Hills: the road is flat on the map; only the height profile, the camera, the physics and the baked ground say it
  climbs, so a hill reads most at a cutting, a sign or a crest and least under the sakura's canopy (it hides the sides).
  Traffic and the police feel no slope and never jump (only your car and the racer's do; the lab's ghosts feel the
  slopes). The sky beams are your car's only. The relief's shade ends in a straight line at a jump's crest (the ramp is
  sharp there). Hiding tracks are fewer with hills (12 against 15 on 4 roads × 60,000 px). Jumps are small hops (up to
  ~9 px, ~0.5 s): the AI straightens up for them and nothing scores for one (scoring is his economy).

- Circuits: the drift loop hardly ever breaks a chain, so a drift quest is mostly the AI's own pace (the skills
  mostly hurt there: only Full Send helps a little). Skills stacked before a camera reach 330+ km/h and the car often
  meets the wall after. Two circuits only, drawn with the mountain road's ground (no art of their own); the camera
  places are road points read off the AI's speed (`TRKS.speed.cams`): change `ctrl` and they need reading again.

- Skills: 14 of the planned 25 are in; five are in use (`SK_LOAD`, fixed to his first five: no way to pick them in the
  game yet), free and unlocked (unlocks and prices are Artem's economy). Cooldowns, and the nine new ones' lengths, are starter numbers. On twisty mountain
  roads speed is mostly grip-limited in bends, so Nitro and Slipstream show less there than on the bridge. Shortcut
  only cuts deep on longer bends (short ones end before the car is over). The Locked tile and the Empty slot are cut
  but not used yet (no unlocks). Old tests that drove by
  holding (`HOLD=1`, Space) no longer drive.

- At top speed the swim's swing is still loose (±30 px). It touches a car about once every few minutes. Better lateral
  control is the next big step if he asks for more.
- The AI lab's shared training is by hand: a pasted brain code becomes `SHIPPED` (see AI lab). No server.
- The economy and shop are waiting for Artem's redesign.
- Stops at lots are skipped while the police chase you (a note says so). That's by design, but it can feel like lots
  are missing.
- Waiting at a lot's way in, a car that keeps going by for 7 s still ends the stop ("No way in"); about 1 lot in 100.
- On narrow two-way mountain roads a honked car pulls over, but with cars coming the other way the AI still waits behind
  it. After 3 honks it stops honking at that car.
- In stop-and-go mountain traffic the AI sometimes bumps a nearly stopped car at walking pace (impact just over the
  25 that counts as a hit). It breaks the drift chain.
- In races you usually take the first area (a quicker launch); racers you're stronger than rarely win an area.

## Canyon Drift Mini (`mini/`, 11 Dec 2026)

Artem, with a photo of a stylised 3D forest race track seen from high behind (kerbs, tyre walls, ponds, rocks,
conifers, a red and a blue car): "Make a project in the same repo with 2 different folders 1 is our project and the
second is the test of more minimal version… The idea is 9:16 game with AI generated roads and the idea is that the game
roads have 1 road to my direction and other direction. Lots of traffic. The car drifts only on the corners so
everything is scripted, and also a litty when go for the surpassing traffic cuz of the high HP of the car. The photo I
attached that's the camera angle I want to have in the game, same the graphics… When hold the screen the car go for
surpassing when not then stay on the lane. For now only Forrest area… When finish tell me what to put to Gemini, so he
will generate the whole graphics and textures u need I don't want you to make the ui and graphics."

His picks (asked): **`classic/` + `mini/`** (the old game moved, history kept); the camera **turns with the road**
(behind the car, the road ahead always up the screen); a crash: **run over, go again** (a card with the distance and
overtakes, tap again, the best saved); **you drive on the right, overtake on the left**.

Mine, to tell him (not asked): **your car never brakes for traffic** ("pass or crash"). A slow car ahead and nothing
done is a crash. In return, the spawner is fair: a player who swings out only when they must can always get through
(see **Fair play**). It could brake behind slow cars instead if he wants it softer.

### Live build (the mini's own artifact)

- "Canyon Drift Mini", private to Artem: https://claude.ai/artifact/V7fn1vBiShzoS9BPgsv9zt (slug
  `e3ae3de2-c969-4a55-bdbb-6f124508dd85`, read mode `owner`). Not the classic's: that one stays as it was.
- Publishing: `list_files` on the slug, then `publish_files` with `base_version` the live version and the files that
  changed: `index.html` (`path` `/home/user/canyon-drift/mini/index.html`), `assets/art.json`, and each new picture in
  `assets/` (`as` `assets/NAME.png`) once Gemini's are cut.

| Version | Published | What came in |
|---|---|---|
| `1797012083-221a` | 11 Dec 18:01 | **Live now.** The first: the whole game with stand-in shapes, after the review's fixes. |

### The game

- One file, `mini/index.html` (~1,100 lines, one `<script>`), **raw WebGL1**, no libraries, no build step. The HUD is
  a 2D canvas over it. A 9:16 column (`#wrap`, the width `min(innerWidth, H × 9/16)`), DPR up to 2.
- **The world**: z up, the map's x, y (y north), metres. A heading `th`: 0 up the map, + to the right; the right normal
  (cos th, −sin th). Vertices are relative to `OX`, `OY` (snapped to 64 m) so floats stay small.
- **The road** (`ROAD`, `roadReset`, `roadPlan`, `corner`, `roadStep`, `roadProfiles`, `roadEnsure`, `rp(s)`,
  `roadXY(s, lat)`): points `DS` 1 m apart, laid ahead from a queue of pieces with eased curvature. Corners: **drift
  corners** (R 26–62 m, 49–106°, kerbs, a tyre wall round the apex's outside, two turn signs before it: `cornerProps`)
  and sweepers, S-bends, straights; the heading kept within `hmax` 1.2 rad of up, so it never comes back on itself.
  Speed profiles on each point: `vp` (your car, √(`grip` × R) with braking `dec` before), `vt` (traffic your way), `vr`
  (traffic coming). The road behind is dropped past 260 m.
- **Decoration** (`DECO`, `decoEnsure`, `decoPlace`, `clearOf`, `nearPond`): laid 300 m behind the road's head, woods
  and clearings by two slow waves along each side, trees (conifers mostly), bushes, rocks, a stump now and then, ponds
  flat on the grass; never on another bit of road (checked ±240 m).
- **Your car** (`P`, `carStep` (shared with the plan), `playerUpdate`, `wantHold`): it drives itself at the road's `vp`
  (cruise `vR` 25 m/s = 90 km/h, + `vRamp` 3 as the traffic gets harder); holding swings it out to the left lane's
  middle (`latK`, `latV`, `latA`) with a surge (`vH` +10 m/s, `accH` 9 m/s²: "the high HP"), letting go brings it
  back (the tail's kick only when it swings out from its own lane). **The drift** is looks only (`MK.drift`): in a corner the body swings out round a pivot near its nose (`psi`,
  a spring, `pivot` 1.25 m), the tail kicks when it swings out at speed, smoke and skid marks off the rear wheels
  (`fxUpdate`); the car stays on its line.
- **Crash** (`hitTest`, `crash`): any car touched (boxes along and across the road, the slide's angle in). The world
  slows (`MK.over.slow` 0.4), a white flash and a shake, both cars spin, then the card (`MK.over.card` 1.5 s). Kinds
  for tests: `onc` (a car coming), `same` (rear-ended a slow one), `side`.
- **Traffic** (`TRAF`, `newCar`, `spawnSame`, `spawnOnc`, `trafV`, `trafficUpdate`, `MK.traf`): your way, bunches of
  1–3 (`sizeS`) at `same` 12.5–17.5 m/s spawned 190 m ahead every `every` 170–260 m (`everyHard` 120–190 at the
  hardest); coming, bunches of 1–4 (`sizeO`) at `onc` 14–19.5 m/s every `onEvery` 0.6–1.5 s (`onEveryHard` 0.4–1.0),
  each car only if fair. Each car keeps a gap (`gap0` 2 m + `gapT` 0.4 s) to the one ahead and slows for corners
  (`trafV`, the one rule for the traffic and the plan). It gets harder over the first `hard` 6,000 m (`ramp()`).
  Seven traffic cars (`TRAF_CARS`, `TRAF_W`), a truck among them.
- **Fair play** (`MK.fair`, `lazyWant`, `lazyPlan`, `fairOK`): before a car coming is let in, `lazyPlan` drives the
  next `T` 9 s at `dt` 0.1 with a **lazy player** (holds only when a slow car's within `trig0` 2.5 m + `trig` 0.95 s
  × the closing speed, back in once `clear` 2 m past it, unless the next one's close enough that it'd go straight back
  out: while out, the trigger's 4 m and `stay` 1 s longer), every traffic car driven by `trafV` as the real ones are
  (queues included), and marks when that player is out in the left lane, widened `pre` 0.8 s before and `post` 0.5 s
  after. `fairOK` drives the new car (behind the car coming ahead of it: the plan's furthest-up one, or the one let in
  just before it in its bunch) and refuses it if it would be within `meet` 0.4 s of the player while it's out, or not
  past the player by the plan's end. A refused car ends its bunch. A new bunch that would start more than 40 m past
  the spawn line waits (the stream's queued up there). So the lazy player never meets a car coming: what kills you is
  not swinging out (`same`), or swinging out when you didn't need to into a car coming (`onc`).
- **Camera** (`CAM`, `camHeading`, `camUpdate`, `camMatrix`, `MK.cam`): behind the car at `pitch` 0.74 rad (42° down)
  and `dist` 38 m (+`distV` 5 at speed), aimed `ahead` 13 m up the road; its heading the road's, averaged from
  `lookFrom` 4 to `look` 30 m ahead, eased over `yawT` 0.35 s. The vertical field `vfov916` for a 9:16 screen; a
  taller screen sees further up the road, the road's width on screen the same on any phone. Fog `MK.fog`.
- **Drawing** (`render`, `glInit`, `BT` batches, `vtx`, `flatQuad`, `billboard`, `carStack`, `STACK`): ground (grass
  round the camera), shoulders, road, kerbs and flat things (ponds, skid marks, shadows) in that order, then every
  standing thing sorted far to near (painter's; no depth buffer): trees, rocks and signs as **billboards** facing the
  camera, anchored at `g` of their height; cars as **sprite stacks** (their top-down picture in `STACK.n` 11 layers from
  `z0` 0.22 to `z1` 1.3 m, the lower ones darker) under a soft shadow (`techPics`). One texture atlas for everything
  standing (`buildAtlas`, 12 px between pictures), four repeating ground textures (`makeTex`, POT, anisotropic),
  premultiplied alpha. The fog is by each pixel's distance (the fragment shader, from the eye-relative position `vE`).
  The ground's texture coordinates never jump: along the road from `sRef`, a multiple of 336 m (a whole number of the
  asphalt's 7, the gravel's 3.2 and the kerb's 2.4 m tiles); the grass from the world's x, y. A lost WebGL context
  (`GL.lost`) stops the drawing and `glBuild` makes it all again when it's back. About 0.5–1 ms a frame in SwiftShader.
- **The HUD** (`hud`, `txt`, `pic`): the distance (m), overtakes, the first run's hint; the title (CANYON DRIFT MINI,
  how to play, your best, Tap to start); the card (CRASHED, distance, overtakes, New best / Your first run / Best, Tap
  to drive again). Plain text for now: Gemini's `ui_*` pictures go in where they're in (the logo for the title's text,
  the card's panel, a hand over the hint, the crash badge over the card).
- **Runs** (`GAME`, `runReset(seed)`, `start`, `again` (the next seed), `onTap`, `update`, `advance`): title → run →
  over (slow-mo) → card. Saves: `canyonDriftMiniBest` `{m, ov}`, `canyonDriftMiniHint` (`'1'` once the first hold's
  done).
- **Input**: a pointer anywhere, Space or ← to hold; Enter or a tap to start / go again (`GAME.waitUp`: the press that
  starts a run isn't a hold).
- **URL**: `?seed=N`, `?auto=lazy|eager|none` (a bot plays), `?pdb=1` (preserveDrawingBuffer, for screenshots), `?fps=1`,
  `?standin` (ignore the art).

### Gemini's art

- `ART` lists every picture the game uses: name → size (`L` a car's length, `h` a standing thing's height and `g` where
  its foot is, `tile` m a texture repeats over, `flat` m a pond's size, `ui` a screen piece). `loadArt` reads
  `mini/assets/art.json` (`{"files": [...]}`) and loads those; anything not there is a plain shape from `standIn` (the
  `ui_*` ones: nothing, the text stays).
- **`mini/gemini.md`** has the four prompts (top: 8 cars, 3 ponds, smoke; side: 6 trees, 4 rocks, 3 bushes, tyres, the
  turn sign, a stump; tex: grass, asphalt, gravel, kerb; ui: logo, card, hand, badge), each self-contained, his photo
  attached as the style reference, on flat magenta (#FF00FF), and which cell is which file.
- **`mini/tools/cut.py SHEET top|side|tex|ui [--show]`** (numpy + Pillow): keys the background (the border's median
  colour; for a coloured one by its channels' lead, so soft edges come out exact and un-mixed), finds the items as blobs,
  takes them in reading order when there's one per cell (else by the cell each blob's middle is in), trims, scales
  (`MAX`) and saves `mini/assets/NAME.png`, then rewrites `art.json`. Textures: cut from the 2 × 2, made seamless
  (blended with themselves moved half a tile), POT; the kerb kept as it is. `--show` writes `mini/art/check_KIND.png`.
  `CUT_OUT=dir` writes somewhere else (a try). Tried on made-up sheets: all 12, 16, 4 and 4 found and named right, the
  smoke's soft edge clean (no pink).
- Cars are drawn from above and stacked in layers, so they must be straight top-down, nose up. Trees and rocks face the
  camera, so they're drawn from the camera's angle (about 40° down).

### Tests (`mini/tests/`, Node; `bash mini/tests/serve.sh` first)

- `run.js "seeds" SECS [lazy|eager|none]` (env `PORT` 8770, `W`, `H`, `CFG`, `LOG=1` each crash with the 2 s before
  it): plays runs with a bot, Again after each crash; per seed km, average km/h, crashes (kind, where), overtakes, the
  share held, cars within 150 m, cars coming let in / turned away, ms a frame (the render's own time; over long runs it
  reads high, ~17 ms, from SwiftShader's queue backing up: measured with a `finish` it stays 0.4–0.9 ms).
- `shots.js OUT [seed]` (env `W`, `H`, `DPR` 2, `CFG`, `CLIP=secs` JPEG frames to `OUT/clip`): stills of the title, a
  straight, a drift, a pass, a car coming close, the crash and the card.
- Numbers (11 Dec 2026), 3 seeds × 90 s: lazy 7.0 km, **0 crashes**, 11.3 overtakes a minute, held 26–29%, ~7 cars
  within 150 m, 75–85 cars coming let in a road; eager 7.1 km, 0 crashes, 11.3 a minute; none: crashes into every slow
  car (all `same`). Long runs (lazy, 420 s, seeds 1 and 2): 11.4 km each, **0 crashes**, 14.1 overtakes a minute, 7
  cars within 150 m, well past the hardest traffic (6 km).
- Found by the long run: a crash at 6.2 km (`onc`) because the plan drove the traffic without queues (a car braking
  behind a slower one was 3.5 m behind the plan, the player swung out 1.5 s early into a car the plan had let in). Now
  the plan and the traffic share `trafV`, and a new car coming follows the one ahead of it in the plan.
- **The review** (a separate agent, proved first on a copy with the best-run save turned round, `m < prev.m`, which it
  found first). On the build before the queue fix it ran the lazy bot on 250 seeds × 600 s: 31 runs with a head-on, all
  the queue hole above (its own queue-aware plan ran them all clean). Also found, fixed the same day:
  - the grass was all fog: the fog was worked out at the corners of one big quad, all past the fog's end (now per
    pixel; the scene's green came back);
  - the gravel and kerbs jumped every 280 m (not a whole number of their tiles) and the grass every 64 m;
  - a lost WebGL context (a phone taking the GPU back) was never rebuilt;
  - the lazy player let go between two cars and swung straight back out, the kick piled on the swing and the body's
    corner clipped the next car (`side`, 1 in 250 × 600 s): now it stays out (`stay`) and the kick is only from its
    own lane;
  - a pond picture taller than wide could reach past the room kept for it; `roundRect` is missing on iOS 15 and
    older (the stand-ins threw, the game never started: a fallback now); far trees bled into each other in the atlas
    (12 px between them, was 6).
  Not fixed: a road piece's length is rounded to whole metres, so a corner's kerbs can start up to ~1 m into the
  straight and the heading reach 1.24 rad against `hmax` 1.2 (harmless).
  Checked after: the 30 seeds that crashed there, 600 s each: 0 crashes; 40 new seeds (300–339) × 600 s: 0 crashes;
  lazy and eager 3 × 90 s: 0 crashes (none: 23, all `same`); the context lost and restored mid-run: drawing again, no
  errors. (The reviewer's sweep, `fair.js "seeds" SECS`: the lazy bot with `?auto=lazy`'s rules, update only, no
  drawing, so 600 s takes about a minute; it was a scratch script, the same as `run.js` without the render.)

### Hooks

`window.__mini`: `ready`, `MK`, `ART`, `UI`, `P`, `GAME`, `TRAF`, `ROAD`, `DECO`, `CAM`, `FX`, `TEST` (`noTraffic`,
`dbg`: each car coming keeps its plan, `c.plan`, and when it should meet you, `c.pMeet`), `KEYS`, `PTRS`, `ATL`, `GL`,
`STACK`, `advance(sec)`, `update(dt)`, `render()`, `start()`, `again()`, `onTap()`, `runReset(seed)`, `rp(s)`,
`roadXY(s, lat, o)`, `proj(x, y, z)`, `lazyPlan()`, `lazyWant(st, cars)`, `fairOK(c, plan, lead)`, `hitTest()`,
`spawnOnc()`, `spawnSame(s)`, `hold(on)`. Stepping as in the classic: `requestAnimationFrame = () => 0`, then
`update(1/60)` or `advance(sec)`.

### Known issues and ideas

- **Stand-in art** until Gemini's sheets come back: plain shapes and plain system-font text. The look is his photo's
  once they're in.
- **The numbers are mine**, his to change: the speeds (90 km/h cruise, +36 km/h swinging out), the traffic's density
  and how it ramps over 6 km, the drift's look, the camera. No money, no score but metres and overtakes.
- No brakes for traffic is mine (see above); the fair play guarantees a way through only for a player who swings out
  when they must. Swinging out early or staying out long is the risk.
- One area (the forest), his words. No sound, no buzz (the classic's juice isn't in it).
