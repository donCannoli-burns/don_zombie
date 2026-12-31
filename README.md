# Don Zombie 1.4.7

A KoLmafia companion for **Softcore Zombie Slayer**. It runs Autoscend's quests, sets a short opening pull list and tries to earn the clan's Sheriff pistol contribution while you advance. Start each new ascension yourself. It never starts the next one.

## Installation

### Install from the KoLmafia gCLI

Run this in a recent KoLmafia build.

```
git checkout donCannoli-burns/don_zombie
```

This repository declares [Autoscend](https://github.com/loathers/autoscend) in `dependencies.txt`. If automatic dependency installation is disabled and Autoscend is missing, run `git checkout loathers/autoscend` as well. Let the dependencies finish installing, then run `don_zombie test` and `don_zombie status`. These two commands spend no adventures.

Use one installation method. A Git checkout includes the prebuilt ASH files. If you installed a standalone copy earlier, back up your edits and move the old `scripts/don_zombie.ash` and `scripts/donz/` outside the KoLmafia directory before switching to Git.

### Optional standalone installation

For a standalone installation, first install Autoscend and its dependencies. Download [install_don_zombie.py](install_don_zombie.py) and run it with Python 3. It reads your local Autoscend files, makes separate companion scripts and leaves the originals in place. No Python packages or network downloads are needed by the installer.

```bash
python3 ~/Downloads/install_don_zombie.py --scripts ~/.kolmafia/scripts
```

Change the installer path if you extracted it elsewhere. For another installation, point `--scripts` at the folder containing `autoscend.ash`. You can omit that option if the installer finds exactly one supported installation. Add `--check` for a dry run. If it reports a missing dependency, verify that Autoscend and both C2T scripts are installed in that same folder. If the installer reports an unexpected Autoscend version, stop and check compatibility.

**Manual installation** — The included `scripts/` tree is prebuilt against loathers/autoscend revision `4ab529d119c2c3fe5b96d45d4cbb2f51f53d90ef`. With the matching upstream scripts installed, copy `scripts/don_zombie.ash` and `scripts/donz/` into your existing Mafia scripts directory. Keep the directory structure. Use one installation method. The prebuilt files still import Autoscend.

## Before ascending

Run `don_zombie prep sim` in aftercore to preview all five sockets. Then choose **one** of the following commands. Each loads the Eternity Codpiece, checks the result, prints a readiness report and stops for **manual ascension**.

| gCLI command | Target gems | Benefit while worn |
| --- | --- | --- |
| `don_zombie prep` | 5 massive gemstones | +50% item drops |
| `don_zombie prep pool` | 3 massive gemstones and 2 giant pearls | +30% item drops and +2 pool skill |
| `don_zombie prep cold` | 3 massive gemstones and 2 glacial sapphires | +30% item drops and +4 cold resistance |
| `don_zombie prep init` | 3 massive gemstones and 2 big bumboozer marbles | +30% item drops and +22% initiative |

I recommend five massive gemstones for the general route. They help across several quest drop checks in a single accessory slot. Use the pearl mix if the Haunted Billiards Room tends to cost you extra visits. Append `sim` to any preset to preview it, for example `don_zombie prep pool sim`. Each invocation defaults to the item preset unless you name a different one.

- **Free pulls** — Blood cubic zirconia, Peridot of Peril and Heartstone come along separately. Prep returns mounted copies to inventory, even when you have no replacements. It never uses them to fill gaps or budgets regular pulls for them.
- **Inventory** — Put the desired gems and Codpiece in inventory or leave them mounted and the Codpiece equipped. Prep keeps matches in place. When short, it reports the deficit and fills from available massive gemstones, giant pearls, glacial sapphires and big bumboozer marbles in that order. It keeps unrelated gems in spare sockets where possible. It never buys, sells, pulls, takes from the closet, uses a booth pick or spends an adventure. The preview does not open the decorator or change gear.
- **Checks** — Review the clan, booth, train mode, Blood Bath cap, free pulls, up to three potential opening pulls and bridge box. These reflect current stock and counters. The script checks actual pull eligibility during the run. The planned bonuses describe the proposed gems. The separate accessory simulation uses your **current** gear, effects and mounted gems, so the two lines can differ during preview. This is a gear check, without a turn-count forecast.
- **Recovery** — Loading requires an idle aftercore session with the king freed. Each change checks the decoration page, the matching KoLmafia socket and the inventory count. If a response cannot be confirmed, the script stops. Earlier changes can remain. Inspect your Codpiece in relay, refresh your inventory and preview again. Rerunning the same preset keeps matching sockets.
- **During the run** — `don_zombie status` reports the sockets. The Maximizer considers the Codpiece when its loaded bonuses help an objective, including item drops, initiative, resistance and pool skill. The pearl mix adds a pool skill goal in the Haunted Billiards Room. Other required gear, explicit exclusions and the Sheriff supply list still apply.

**Upgrading from 1.3** — The old raid setup command is now `don_zombie prep raid`. Update any aliases that used plain `prep` for Mayor Ghost or Chester.

## First run

1. In KoLmafia, review Autoscend's relay settings, especially shopping, resource usage, end-of-day consumption and tower stops. **Running spends adventures and can use pulls, Meat, consumables, daily resources and booth picks.** The opening pull limit does not cap spending elsewhere.
2. Manually ascend into Softcore Zombie Slayer. Finish any open intro choice. Join the clan you want to credit. Have a VIP Lounge key, an installed clan photo booth and a free prop pick or an existing supply list. For automatic tracking, begin before the deputy fight, ideally on turn zero. If you already contributed this run, see [Starting after a manual donation](#starting-after-a-manual-donation).
3. Run these commands separately in the gCLI.

```
don_zombie test
don_zombie status
autoattack 0
```

Check the clan name, pull stock and booth counters. If you previously enabled turbo, use `set auto_turbo = false`. This companion skips turbo. Autoattack stays off until you change it.

4. Pick one command. Repeat it when resuming after a stop or rollover.

| Command | Result |
| --- | --- |
| `don_zombie run` | Quest through the tower, then leave the prism and final class to you. |
| `don_zombie run pm` | Also attempt to release the king and finish as a Pastamancer. |
| `don_zombie finish pm` | Attempt only the prism or the remaining class choice for this recorded run. |

Use `sc`, `tt`, `pm`, `sa`, `db` or `at` for Seal Clubber, Turtle Tamer, Pastamancer, Sauceror, Disco Bandit or Accordion Thief. The class code applies only to that invocation. The script respects `auto_stayInRun`. It stops if the quest state or the live text of choice 602 is unexpected. A configured KoLmafia king-liberation script may still run. Use Autoscend's relay interrupt button for a planned pause. Keep the session exclusive while it runs.

## Where the turns and pulls go

- In the first 60 turns of day one, the opener tries at most three eligible items from Hagnk's, in order. It looks for a mafia thumb ring, replica bat-oomerang, etched hourglass and Buddy Bjorn. It skips gear already present and stops the opener at ten remaining pulls. It can finish the opener with fewer than three items. It does not fill gaps by purchasing these items.
- A smut orc keepsake box is a separate bridge pull. Regular Autoscend quest, consumption and bedtime logic can use the remaining pulls. The companion limits the standard Ronin item pull helpers to stock already in storage. Other shopping and Meat use remain possible.
- Skill buying targets Insatiable Hunger, Plague Claws and Ravenous Pounce in that order when offered, then finishes Anger and Master. Horde restoration checks minions. The route keeps normal questing while waiting for hunters, with no dedicated deputy farming loop.
- Before the contribution, the script prioritizes the supply list, then the fake arrow-through-the-head and astronaut helmet as prop picks allow. It uses an early Towering Muscles if possible and spends remaining effect picks on Wild and Westy! It skips additional booth setup once the contribution is resolved or waived.

## Shadow Rifts and Rufus

**Normal runs skip the pay phone and Shadow Rifts.** An unfinished Rufus quest, a rollover or a manual hand-in won't send you back for more fights. Don Zombie also skips getting Shadow Waters from a lodestone during 8-bit or other buff preparation. You can keep the lodestone or use it yourself. If a Rift opponent appears unexpectedly, the normal combat handler stops before using any skill. This does not change the tower fight against Your Shadow.

If you were stuck, finish any open fight or choice in relay, then resume with your usual `don_zombie run` command. You can leave the Rufus quest unfinished.

| Command | Behavior |
| --- | --- |
| `don_zombie rift` | Show Rufus status, entrance, Shadow Affinity, today's Rift fights and the choice countdown. Read-only. |
| `don_zombie rift free` | Attempt a batch of free fights **now** on an existing artifact or items quest. This never enables Rifts for later runs. |

The optional batch requires a recorded Don Zombie run, autoattack off, an active Shadow Affinity effect, an entrance you already selected and no lodestone. For an items quest the entrance must offer the requested drop. The command never chooses a different entrance. Pick up or turn in the quest yourself. Handle entity quests and the Labyrinth in relay.

Equip enough elemental weapon damage and accuracy first. The batch estimates whether your current gear can kill every local opponent in three hits and checks your HP. It uses ordinary attacks only, with a four-attack limit and a stop if enemy HP fails to drop. It never casts Bilious Burst. The estimate can be wrong, so watch the first fight and finish in relay if needed.

Each batch is capped at the starting Affinity duration or 11 attempts, whichever is smaller. The command checks Affinity before every fight and stops at a pending choice, a queued noncombat, a finished quest or a change of entrance. It also stops if Affinity or the combat counters fail to advance, a turn is spent, or adventures or horde drop. These checks cannot undo an unexpected cost.

## Resuming the MacGuffin quest

If the war is finished and the tower is still locked, run `don_zombie status`. It lists open Council quests and the tower stage. At `questL11MacGuffin = step2`, it also shows the individual branches, desert progress, Staff pieces, diary, Copperhead Charms and Talisman.

A resumed run can show the Palindome as started while Shen and Ron are still unstarted. Without their charms the character cannot make the Talisman o' Namsilat needed to reach Dr. Awkward for the Staff of Fats. Run `don_zombie run` as usual. Before the Shen task, the script checks for missing progress and refreshes the quest log. If needed, it rereads your father's MacGuffin diary from inventory at most once per invocation. The check costs no adventures or pulls. KoLmafia updates the quests from the responses. Ordinary quest adventures resume once available.

If no task can run with usable adventures left, Don Zombie prints the outstanding quests and skips bedtime, including its mail cleanup. Check the quest log in relay if a Copperhead quest is still missing. Normal end-of-day and rollover handling stays in place.

The Kramco Sausage Goblin message concerns an optional fight. When there is no useful location for it, the script skips it and prints a debug line. Magical sausages stay off the Zombie Slayer menu.

## Island War recovery

If the run stopped with `War still active with no eligible task`, run the following in the KoLmafia gCLI. Keep your current side and sidequest preferences. You can resume the same ascension.

```
git update donCannoli-burns-don_zombie
don_zombie test
don_zombie status
don_zombie run
```

**Sidequests can belong to either camp.** The planner considers only unclaimed quests. Your camp’s completed quests still count toward battlefield kills. A quest completed for the other camp is closed and gives your camp no bonus. The route also skips collecting and turning in flyers once either camp has the Arena.

For example, a frat run with the Arena, Junkyard and Lighthouse gets eight defeats per standard battlefield victory. If the hippies have the Orchard and Farm, the script can continue past 64, consider the Nuns at 192, and pass 458 without waiting for the Farm. No spy wish is needed to resolve that stall. Neither camp’s recorded credit changes.

**Status and equipment.** Before and during the war, `don_zombie status` lists missing uniform pieces, counting inventory, equipped gear and the closet. During the war it also shows each sidequest owner, the current side’s count, enemies defeated, kills per battle, flyers and flyer ML. The battlefield route verifies the selected uniform and stops on a failed adventure or three consecutive encounters without confirmed progress. It leaves casualty tracking to KoLmafia.

**Arena recovery.** If every regular task declines and the Arena is the only reachable planned sidequest blocking the battlefield, Don Zombie checks for free fights. Autoscend can also take a scaling fight if its estimated flyer cost fits the expected battlefield savings. If the flyers are missing, no useful fight is available or two attempts add no flyer ML, the fallback takes one battlefield encounter. The whole task list runs again so newly reachable quests and the normal Arena turn-in can proceed. New flyer credit clears the missed-attempt count. This leaves `auto_ignoreFlyer` unchanged.

### Resuming after a candy map stop

If a run stopped at a dark house with “You're not actually in a choice adventure” or kept reporting an open choice even after a refresh, update to 1.4.3 or later and repeat `don_zombie run`. The script can leave the Trick-or-Treating overview (choice 804) on its own. It stops for combat, pending fight or choice chains and unrelated choices, and prints the round and choice number for troubleshooting.

Counting free fights now reads KoLmafia's stored block without opening the map. The script finishes zombie healing and other pre-adventure work before reopening the block and checking the live house link. If a house fails to start a confirmed fight, the script skips the remaining candy houses for that invocation and lets the route consider other options. It never spends five adventures to change blocks or marks the whole map complete after a failure.

## Getting three hunter brains with the model train set

The ideal sequence is **fight a hunter on Coal Hopper, then reach Trackside Diner on the next combat**. The fight gives one hunter brain and the powered Diner can give two copies. The Diner can also copy a brain from an earlier stop if no other eligible food has dropped. Hunter brains grant skill points when eaten. Boss brains remain useful food. The train planner only targets hunter brains.

| gCLI command | Result |
| --- | --- |
| `don_zombie train` | Show the next Coal Hopper and Diner opportunity, cooldown, pending hunter drop, observed copies and triples this ascension. |
| `don_zombie train auto` | Default. Double the Diner while remaining fullness exceeds hunter brains on hand. Protect a pending drop even if you eat the original. Otherwise double Muscle or, from level 11, needed bridge parts. |
| `don_zombie train brains` | Keep coal before the Diner even when full. Also try to fit available Tavern work before coal when another hunter may be due. |
| `don_zombie train off` | Leave the track and quest order alone. Prevent automatic installation in an empty workshed and automatic replacement of a train. |
| `don_zombie train stock` | Use Autoscend's usual train, workshed and quest choices. |

These commands only inspect the train or save the character preference `donZ_trainMode`. Use `don_zombie run` or `don_zombie run pm` to apply the plan. A typical first test is `don_zombie train brains`, then your usual run command. Return to `don_zombie train auto` for speed-focused runs.

### Timing and accounting

- **Before a hunter**, when coal is next and you have reached the next hunter's level, the script favors available quests in wandering zones. In `brains` mode it can move the non-wandering Tavern Cellar earlier between hunters. The level and last observed hunter turn only suggest when the hunter may arrive.
- **After a confirmed hunter brain drop**, a normal food drop can replace it. Other brains and items stolen with Smash & Graaagh do not count. While the Diner is more than one advance away, the script favors existing quest stages with no ordinary food listed in KoLmafia. Examples include parts of Spookyraven Manor, the Bat Hole and the castle basement. It preserves task conditions, early setup, free fights and the Sheriff check. It avoids reordering for Lucky! and queued forced noncombats. If no suitable task can run, normal questing continues. The script adds no filler fights, banishes or deliberate escapes to time the train.
- **When track changes are available**, the script can bring coal and the Diner to the next two stops after a hunter drop. It leaves an imminent Diner in place. Each change locks the track for **40 train advances**. The script checks the live workshed before submitting and stops if it cannot verify the saved layout. Both layouts keep the Logging Mill and retain ore while the Trapper needs it.
- **Observed triples** require a hunter win with an actual brain drop, followed by two hunter brains in the expected Diner payout. The copy total counts just the extra brains. For example, two copies and one triple describe three brains in total from that sequence. A missed message, a new hunter, a different food drop, a manual track change or a combat outside the observer can affect the result. The script uses actual inventory for eating and horde management. It cannot guarantee three brains from every hunter.
- With `auto_workshed` on automatic, Autoscend can install an available train in an empty workshed. The Diner modes keep that train after the bridge. An explicit `auto_workshed` choice takes precedence, including in `off` mode. Don Zombie adds no purchase or pull for the train.

## Monster Level from BCZ Blood Bath

Don Zombie uses [BCZ: Blood Bath](https://wiki.kingdomofloathing.com/BCZ:_Blood_Bath) automatically when Autoscend requests more ML and the bonus fits. Bloodbathed lasts 30 adventures and adds 5 ML per level, up to 75 ML, along with +100% weapon damage and +5% combat frequency. At level 8 the bonus is +40 ML.

| gCLI command | Result |
| --- | --- |
| `don_zombie ml` | Show the source, ML bonus, remaining duration, next cost and any reason the cast is blocked. |
| `don_zombie ml off` | Stop new Blood Bath casts by Don Zombie. Active turns remain. |
| `don_zombie ml 2` | Set the character's daily cap to two. Values from 0 to 5 are accepted. |
| `don_zombie ml auto` | Restore the default of three casts per day. |

These commands only display or change settings. Use your normal `don_zombie run` or `don_zombie run pm` to adventure. The preference `donZ_bczMaxCasts` persists across runs. Mafia's `_bczBloodBathCasts` counts all casts it recorded today, including manual casts.

- The first three casts cost 11, 23 and 37 Muscle substats. That's 71 total for up to 90 turns. Raising the cap to four or five allows additional casts at level 10 or above for 110 and 230 more substats respectively. The script preserves your current level and honors Autoscend's BCZ restrictions, including its powerleveling check.
- Use a blood cubic zirconia in inventory, already equipped, or socketed in an available Eternity Codpiece. The handler borrows an accessory slot when needed and restores it afterward. It leaves the supply list alone. It never buys, pulls or sockets the gem.
- The route checks the requested ML target and `auto_MLSafetyLimit`. For example, at level 8 with a limit of 100 and 61 current ML, it skips the +40 cast. With no explicit limit the ordinary target is 150. This checks the cast at the time of use. Gear changes, level gains and other ML sources can still change the total.
- General pre-adventure preparation skips new casts when targeting noncombats. Explicit quest requests for high ML, such as Oil Peak or the Defiled Cranny, can still use the effect. A queued forced noncombat blocks both. The route never extends an active Bloodbathed effect.
- If the effect or cast count is uncertain, check `don_zombie ml` and the session log. The daily marker `_donZ_bathPending` prevents repeating a spend at the same cast count. It stops blocking when the recorded count advances or at rollover.

## Starting after a manual donation

If you **already contributed the Sheriff pistol supplies this ascension** and Don Zombie missed the fight, finish any open encounter and run these commands separately in the gCLI.

```
don_zombie pistol donated
don_zombie run
```

The first command sets `_manualPistolDonation` for this character, day and ascension. It works even before your first scripted turn. The summary shows `Pistol donated` with a manual label. Don Zombie skips booth setup and releases the supply list so the Haunted Boiler Room can use the unstable fulminate. This declaration changes only local routing. It spends no turns, grants no clan credit and leaves the saved combat result alone.

Use `don_zombie pistol` to check the result or `don_zombie pistol off` to undo the declaration. KoLmafia clears it at rollover. On the next ascension, Don Zombie discards a stale declaration the first time it checks the pistol. The original saved result applies again within the same ascension. If you still need the override after rollover, declare it again.

You can also use `set _manualPistolDonation = true` or `set _manualPistolDonation = false`. After setting it to true directly, run `don_zombie pistol` in the same ascension to bind it to this run. The `don_zombie pistol donated` command does both steps immediately.

## Protecting the contribution

The deputy follows the earlier hunters. The script tries to defeat those hunters in order. Starting at level 8 it forces the list into the off-hand in zones marked for wanderers until the pistol is resolved. It checks the pinned clan and puts Check for photo booth supplies before the normal attack against Deputy Nick Soames & Earl. A qualifying win contributes to the clan unlock. A successful check by itself does not establish a win.

If the script stopped in the Hidden Bowling Alley because the list came off, run `git update donCannoli-burns-don_zombie`, then `don_zombie test` and your usual `don_zombie run` command. Leave the pistol check enabled. No retry or waiver is needed for this gear stop.

While the list is required, the final Maximizer pass ignores conflicting off-hand items and two-handed weapons. The script also clears those conflicting requests from Autoscend’s equipment plan for the current adventure. That keeps the post-combat Maximizer from demanding the McHugeLarge left pole while the off-hand is locked. Later stat-gain and HP/MP checks preserve the same slots, so you can still use the candy cane sword cane for bowling. If a late swap displaces a verified list, the script tries to put it back once when the weapon allows it. If the pistol is pending and the Boiler Room requires the unstable fulminate, the script stops so you can resolve the deputy elsewhere. Once the pistol check is resolved, it keeps the fulminate equipped in the Boiler Room. It stops before adventuring if either required item comes off and cannot be verified.

Use `don_zombie status` to inspect the local record. It tracks fights seen during this script's runs. It cannot reconstruct earlier manual play or read the exact clan-wide progress. The script temporarily uses the spadingScript slot for combat observations, so a normal observer such as Excavator will not run during that period. Autoscend's setting restoration runs on normal exits and handled aborts. If the client crashes, check that your usual scripts are restored before resuming.

| Status | What to do |
| --- | --- |
| waiting | Keep questing. If gear conflicts, resolve the conflict before continuing. |
| requested / primed | The check was requested or acknowledged. If stopped, inspect the open fight in relay before issuing another command. |
| donated | The script saw a victory and matching pistol supply message for the pinned clan. |
| donated with a manual label | You declared a contribution. Use `don_zombie pistol` to see the saved result. |
| unlocked | KoL says the clan has enough supplies. Continue the run. |
| unverified | Inspect the session log and booth. The script will not count an unconfirmed win as a donation. |
| waived | You chose to skip the remaining pistol check for this ascension. |

If the deputy fight is open with the list equipped and the check still available, use `don_zombie check` before attacking. If you have no skill, avoid attacking and inspect the fight in relay. After a confirmed escape or loss where the encounter is still available, use `don_zombie retry` and then resume. A defeated deputy cannot be retried that ascension. If you want to skip the check for the rest of this ascension, `don_zombie waive` releases the check for this ascension only. It does not grant or record a donation. Then resume with your preferred run command.

## The other Sheriff props

The badge comes from Mayor Ghost in Dreadsylvania. The moustache comes from Chester in Hobopolis. Coordinate the boss with your clan. This script does not open a dungeon, start a boss fight or take loot.

1. In the correct clan, disable autoattack and run `don_zombie prep raid`. This can spend a prop pick and unequip a two-handed weapon. Check your weapon, buffs and survivability before starting.
2. Start the agreed fight manually. Before attacking, run `don_zombie check`. This sends the supply skill and checks the response. The boss can act that round.
3. Finish the fight in relay and confirm the supply message. This helper does not track the final raid receipt. Once the clan has unlocked a prop, claim it separately at the booth with an available prop pick.

## Maintenance and scope

For a Git installation, use `git update donCannoli-burns-don_zombie` in the gCLI, then run `don_zombie test`. Use KoLmafia's script manager to remove a Git installation. For a standalone installation, rerun the Python installer after an Autoscend update and then run the tests. Back up local edits first. To remove a standalone copy when idle, remove only `scripts/don_zombie.ash` and `scripts/donz/`. Character preferences use `donZ_`, `_donZ_` and `_manualPistolDonation`.

Version 1.4.7 was replayed offline with 16 adventures, the war complete and both Copperhead quests unstarted. Version 1.4.6 reached bedtime. The updated route read the diary once and selected the Copperhead Club. Additional tests covered a missing diary, an unrecognized response, partial progress, an existing Talisman, a due Kramco fight and normal bedtime conditions.

KoLmafia r29577 verified the main script, pre-adventure hook and observer. An offline replay reproduced the Hidden Bowling Alley stop on 1.4.3. On 1.4.4 the same gear passes kept the list and equipped the cane. A Haunted Laundry Room replay checked the separate Autoscend post-combat Maximizer pass with the off-hand locked. On 1.4.5, offline sessions tested declaring a donation before the first scripted turn, undoing it, preserving a confirmed result, rollover and same-day ascension. Boiler Room replays covered a pending donation, a manual declaration and a late loss of the fulminate. Version 1.4.6 was tested against all 1,458 combinations of selected side and six sidequest owners (fratboy, hippy or none). One replay reproduced the 64/1,000 stop on 1.4.5. With simulated fights and a Nuns hand-in, the new route reached the boss without changing opposing credit. The 158 embedded tests include Copperhead recovery, manual donation handling, supply list protection, Rift entrance and quest checks, combat limits, candy-map parsing, encounter guards, Island War routing, Codpiece presets, free pulls, Maximizer goals, ML limits, costs, train layouts, cooldowns and reward parsing. Mock sessions tested leaving choice 804 on resume, retaining unrelated choices, preparing before a house selection, and handling successful and failed fight requests. An offline replay reproduced the level 13 stall at 1,319 flyer ML. With simulated encounters and sidequest hand-ins, both the Arena and battlefield fallback routes reached the war boss. Simulated Codpiece tests covered returning all three free pulls, repeat runs, all four presets, incomplete responses, refused changes and in-run equipment scoring. Offline KoLmafia sessions exercised the workshed choice and all eight slots, a server lockout, hunter drops, paired Diner rewards, food replacement, duplicate pages and ascension resets. A replay checked the order and conditions of all 54 Zombie Slayer tasks. Other simulations covered Blood Bath with both gem setups, hunter combat ordering, missing gear, wrong clan and recovery. The tests used saved pages and simulated responses. No live ascension, socket edit, train change, brain duplication, cast, booth visit, raid, pull, prism choice or speed benchmark was performed. Watch the first run, especially the deputy.

### References and license

- [Autoscend source and setup](https://github.com/loathers/autoscend) and [tested revision](https://github.com/loathers/autoscend/tree/4ab529d119c2c3fe5b96d45d4cbb2f51f53d90ef)
- [Decorate Your Eternity Codpiece](https://wiki.kingdomofloathing.com/Decorate_Your_Eternity_Codpiece) and [Loathers’ Codpiece analysis](https://loathers.net/analysis/2026-01-eternity-codpiece/)
- [Zombie Slayer strategy](https://wiki.kingdomofloathing.com/Zombie_Slayer/Strategy) and [Model train set stations and rules](https://wiki.kingdomofloathing.com/Play_with_your_train)
- [Zombie Slayer](https://wiki.kingdomofloathing.com/Zombie_Slayer), [Check for photo booth supplies](https://wiki.kingdomofloathing.com/Check_for_photo_booth_supplies), [Behind the Gash](https://wiki.kingdomofloathing.com/Behind_the_Gash)

Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend. Don Zombie changes the entry point, pull and skill priorities, horde checks, workshed routing, Island War recovery, candy map handling, Codpiece prep, pre-adventure gear, Blood Bath decisions, combat order, supply tracking and end-of-run handling. Distributed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). See LICENSE.txt. This is an independent adaptation.
