# Flick Six Football

An original phone football game in one self-contained `index.html` (HTML + CSS + JavaScript, canvas field). Open the file in a browser, or save it to a phone's home screen. The only outside resource is Google Fonts.

Saves to `localStorage` (keys start with `f6_`): game in progress (`cur`), quick game record (`rec`), two-minute drill record (`drill`), last team (`lastU`), quarter length (`qlen`), sound setting (`snd`).

## Modes
- **Quick Game**: pick your team and an opponent, 2, 3 or 4 minute quarters. A tie after Q4 plays one overtime period.
- **Two-minute drill**: you trail by 2 to 7 with 2:00 left, ball on your own 25, three timeouts. The drill ends on a score, a turnover, a punt or the clock. Win streaks are saved.
- **Season**: planned.

## How it plays
- **Offense**: pick a play card, tap the field to snap. Flick to pass (direction sets the angle, speed sets the distance); tap a receiver to lob. Hold and drag to steer a runner, swipe sideways to juke. If you don't steer, the runner follows his lane and slides away from the nearest tackler.
- **Defense**: pick a call, tap a defender to control him, tap the field to snap, hold and drag to move. On a keyboard: arrows or WASD move, Space switches to the defender nearest the ball, type a jersey number to pick one, Enter snaps.
- **Clock**: plays use their real time ×1.5, plus 3 seconds, plus runoff between plays while the clock runs: normally 21s; 9s in no-huddle (a team trailing in the last two minutes of a half, or any team in the last two minutes before halftime, and always in the drill); 33s when the CPU is ahead in the last five minutes.
- **Timeouts**: three per half (two in overtime), shown as pips under each team tag. When a play ends in bounds, the play sheet offers **Timeout** (gives back the runoff), **Spike it** (gives back the runoff, costs a down) and, when you lead in the 4th, **Take a knee**. If the runoff would end a half you still need, one of your timeouts is called automatically. The CPU uses its timeouts when it is behind late.
- **After a touchdown**: kick the extra point (timing meter) or go for two from the 2 yard line. The CPU goes for two late when the score calls for it.
- **Rosters**: every team has a made-up 22-man roster (names and numbers seeded from the team, so they never change). Names show on catches, tackles, sacks, picks and touchdowns.
- **Box score**: the final screen shows total, passing and rushing yards, turnovers, sacks and a player of the game.
- **Sound**: small synthesized effects (whistle, snap, hits, crowd, kicks), no audio files. Toggle on the home screen or in the Menu.

## Tuning (measured with the simulator, 400 plays each, no steering)
| | Before | After |
|---|---|---|
| Inside run, median gain | 3 yds | 4 yds |
| Outside toss, avg gain | 3.3 yds | 4.1 yds (more breakaways) |
| Interceptions on imperfect throws | ~11% | ~3.5% |
| CPU inside run, avg / TD rate | 5.9 yds / 3% | 8.4 yds / 4% (with your defender on autopilot) |

What changed: blockers get assignments at the snap (tackles and guards take the linemen, the center climbs to a linebacker, receivers take the corners), hold defenders and drive them off the lane; defenders who shed a block need a moment to recover. Interception odds are lower, aim assist reaches further on long throws, CPU runners are a touch slower, and deep defenders take better pursuit angles.

## Debug simulator
Open `index.html#debug` and use the console:
- `F6.sim('dive','base')` plays one snap headlessly and returns the result (`type`, `g` yards, `by`, `who`). Options: `{los, poss, u, c, at, tgt, lead, err}` (throw time, target receiver index, lead and error in yards).
- `F6.st()` returns the current game state.

## Code map (all in `index.html`)
- `TEAMS`, `roster(t)`, `Store`, `Snd`/`sfx(name)`.
- `ROUTES`, `PLAYS`, `DEF`.
- Flow: `newGame`, `startDrill`, `possess`, `prePlay`, `afterPlay`, `tick`, `runoff`, `autoTimeouts`, `clockAct`, `pat`, `twoPoint`, `goNext`, `finish`, `cpuFourth`.
- On-field: `lineup`, `snap`, `assignBlocks`, `step`, `protect`, `coverage`, `cpuQB`, `throwTo`, `air`, `catchBall`, `runStep`, `block`, `endPlay`, `credit`, `boxScore`.
- Coordinates: `x` is yards from the middle (sidelines ±26.65); `y` is yards from the offense's goal line (0 to 100). The offense always moves up the screen.

## Next steps
1. Season mode: 17 games, standings, playoffs, title game (reuse `newGame`, `possess`, `finish`; the box score is ready for season stat totals).
2. Team playbooks: a few signature play cards per team, also used by the CPU.
3. Short first-game tutorial.
4. Open question: keep real city names or make them up too.
