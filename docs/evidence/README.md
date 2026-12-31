# Shape Bastion campaign evidence

Run `blood check`, `blood lint` and `blood test --show-output`. The full runs in [campaign_tests.blood](../../campaign_tests.blood) use the [survey policy](../../survey.blood) at 60 simulated ticks per second with 175g. Each tower, chassis and specialization is paid for. The script spends between waves and tries available orders every five seconds. It never enables Risk. Time here is simulated.

| Contract and plan | Result | Kills | Lives left |
| --- | --- | ---: | ---: |
| Expedition, Meridian, mixed | 100 cleared | 2,670 | 23 |
| Expedition, Meridian, second roster without Mint | 100 cleared | 2,670 | 23 |
| Expedition, same mixed plan without track purchases | Breach on 70 | 1,600 | 0 |
| Expedition, Switchback | 100 cleared | 2,670 | 23 |
| Expedition, Narrows | 100 cleared | 2,668 | 21 |
| Expedition, Palisade | 100 cleared | 2,670 | 26 |
| Expedition, Short Cut | 100 cleared | 2,670 | 23 |
| Expedition, East Lock | 100 cleared | 2,670 | 23 |
| Iron, no income or selling | 100 cleared | 2,670 | 1 |
| Siege | 80 cleared | 1,986 | 23 |
| Outpost | 60 cleared | 1,300 | 23 |
| Rush | 40 cleared | 765 | 20 |

Triage can increase lives above 20. The control leaves its unspent gold idle. Its loss shows the effect of specialization on this particular formation. The tests do not establish that buying more towers instead would always fail, that every path is equally strong, or that players will find each map equally challenging. The original real-economy Patrol run is in [game_tests.blood](../../game_tests.blood).

## What the camera shows

Regenerate current captures with `python3 tools/forge_evidence.py`, or rebuild the whole media set with `sh tools/forge_media.sh`. The native offscreen renderer uses 1168 × 660 logical points. LightCraft develops Retina captures, SoundCraft supplies the existing march, LoopCraft converts the audio and FilmCraft assembles the two clips. The backing track is only in the videos.

| Evidence | Scenario |
| --- | --- |
| [Opening](after-open.jpg) and [Switchback](after-chart.jpg) | First purchase configuration and the Outpost limit |
| [Workshop](after-inspector.jpg), [Relay](after-relay.jpg), [masterwork](after-masterwork.jpg) | Upgrade preview, an active survey triangle and a completed Forge with Watch minor |
| [Seal draft](after-draft.jpg) and [Intel](after-intel.jpg) | Real wave 15 clear, selection and next three orders |
| [Victory](after-win.jpg) | Real wave 100 clear and optional overtime |
| [Combat](after-combat.jpg), [Star](after-boss.jpg), [folio](after-folio.jpg) | Scripted demonstrations with extra gold |
| [Workshop clip](after-gameplay.mp4) | Funded showcase of placement, Relay IV, Salvo and Overdrive |
| [Campaign clip](after-campaign.mp4) | Earned wave 15 draft, Intel, Risk and targeting on Switchback |
| [Iron comparison](iron.mp4) and [old](before-iron.png) / [new](after-iron.png) banners | Enable Risk before deployment, cycle to Iron, launch wave one. The top sequence shows the original PR at `731b333`. The bottom shows the fix. Each UI event advances one frame of the comparison per second. |
| [Masterwork reel](armament-parade.gif) | AniCraft sequence with all 34 Forge V signatures |

The workshop and Relay stills use funded fixtures. The win, draft and Intel captures run the full policy to the requested wave and fail the capture if the game never reaches that state. The Iron comparison uses a separate headless replay of the button sequence in the contract regression test.
