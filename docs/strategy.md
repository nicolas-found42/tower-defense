# Designing the expedition

## What should change a player's decision?

The original game had 34 hulls, one route, a two-step upgrade curve and ten waves. More waves alone would reward repeating the same purchase. A larger roster would put more pressure on an already six-page shop. The workshop instead makes a familiar tower useful in several roles. A second decision, the triangle, makes the best location depend on what the player plans to build nearby.

[Ninja Kiwi's game overview](https://store.steampowered.com/app/960090/Bloons_TD_6/) describes three upgrade paths, activated powers, heroes, challenges and longer-term progression. The [balance notes on crosspaths, boss specialists and damage types](https://store.steampowered.com/news/posts/?appids=960090&enddate=1644291481&feed=steam_community_announcements) explain why a nominal choice may still have one dominant answer. [Update 58](https://store.steampowered.com/news/app/960090/view/687524138834722833) illustrates how different roles can emerge from the same underlying tower. We used those design questions for an original geometric defense, keeping its own units, visuals, maps and economy.

## GitHub reading

[Awesome FOSS Games](https://github.com/bruce965/awesome-foss-games) and [Awesome Android Games](https://github.com/quantavil/awesome-android-games) both point to Mindustry. They are discovery routes to one example. [Mindustry's wave generator](https://github.com/Anuken/Mindustry/blob/master/core/src/mindustry/game/Waves.java) stages overlapping enemy groups and boss progressions. Here each dispatch after ten has a primary formation and a visible counter, then a second chapter-specific group from wave 20. The player can scout a difficult pairing without decoding additional enemy art.

The Android list also points to [Anuto's wave manager](https://github.com/mjaun/android-anuto/blob/33ed89e382c8e05c83ed4e92a00871107144a437/app/src/main/java/ch/logixisland/anuto/business/wave/WaveManager.java). Its early-wave reward prices remaining danger. Risk uses a different trade. Before dispatch the player opts into a harder formation, and only a clean defense earns the premium. This keeps each dispatch and its payout legible.

[ArtCraft's companion list](https://github.com/storytold/craft-anything/issues/2948) informed the tool inventory. The asset pipeline uses all twelve companion apps across the game art, source materials, survey, and presentation media. The atlas, pricing ledger and printable guide additionally use publishing tools in the [Storytold organization](https://github.com/storytold).

## How to challenge the design

- Compare the mixed defense with the same planned sites, chassis upgrades, captain timing and seal slots while withholding track purchases. A loss establishes that those purchases matter to this plan. It cannot rule out a different winning plan that spends the saved money on extra bodies.
- Check a second roster without an income tower and a different allocation of Relay specialists. Check Iron separately because buying a Mint there is a poor use of a slot.
- Try to disprove placement incentives with a straight line, a long edge or overlapping triangles. The bonus should disappear on sale of the only Relay, and should never stack.
- Change map with the same purchase list and relocate blocked cells to nearby sites. A win establishes a viable opening and endgame, while close survival or differing losses help identify routes to investigate.

The [results](evidence/README.md) cover deterministic runs. Equal depth to an established commercial game remains an open playtest question. In particular, one policy wins across all six charts. Measure whether independent players discover competing solutions, adapt between charts and choose different builds when chasing a high score. No online play, persistent account progression or community level editor is included.
