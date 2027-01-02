# Don Zombie

Don Zombie runs **Softcore Zombie Slayer** ascensions in KoLmafia. It follows [Autoscend](https://github.com/loathers/autoscend) through the Council quests and the tower while looking for a chance to earn Sheriff pistol supplies for your clan’s photo booth.

You start each ascension yourself. By default, Don Zombie stops at the prism so you can choose your next class.

[First run](#first-run) · [Sheriff props](#sheriff-props) · [Speed settings](#speed-settings) · [Resuming a run](#resuming-a-run) · [Updates](#updates)

## First run

### Install in KoLmafia

Enter these commands one at a time in the gCLI. Let the checkout and its dependencies finish before running the test.

```text
git checkout donCannoli-burns/don_zombie
don_zombie test
```

KoLmafia normally installs Autoscend automatically. If you disabled dependency installation and need Autoscend, run `git checkout loathers/autoscend` and repeat the test. Use just one [installation method](#other-installation-methods).

### Before you ascend

Review Autoscend’s relay settings for shopping, consumption, bedtime and tower stops. **A run can spend adventures, pulls, Meat, consumables, daily resources and photo booth picks.** The test and status commands spend no adventures.

If you own an Eternity Codpiece, you can [prepare the sockets](#eternity-codpiece) in aftercore. Run `don_zombie prep sim` to preview the default setup, then `don_zombie prep` to load it. Skip this step if you’ve already ascended.

Ascend manually into **Softcore Zombie Slayer** and finish the opening choices. Join the clan you want to credit. For the pistol, you’ll need a Clan VIP Lounge key, a clan photo booth and either a supply list or an unused prop pick. Start before the deputy fight, ideally on turn zero. If you already contributed this ascension, [declare the donation](#if-you-already-donated) before running.

### Start questing

```text
autoattack 0
don_zombie status
```

Check the clan, pistol status and storage inventory. Leave autoattack off so the deputy survives long enough for the supply check. If you use Autoscend’s turbo mode, disable it with `set auto_turbo = false`. Both settings stay changed until you change them back.

Choose **one** command. Use the same command to resume after a pause or rollover.

| Goal | gCLI command |
| --- | --- |
| Run through the tower and handle the prism yourself | `don_zombie run` |
| Run through the tower and finish as a Pastamancer | `don_zombie run pm` |
| Handle only the prism or remaining class choice for a recorded run | `don_zombie finish pm` |

Replace `pm` with `sc` for Seal Clubber, `tt` for Turtle Tamer, `sa` for Sauceror, `db` for Disco Bandit or `at` for Accordion Thief. The class code applies to one invocation. **`auto_stayInRun = true` keeps the prism intact** even with a class code. A configured king-liberation script may run after you free the king.

Keep the session free of other automation. Use Autoscend’s relay interrupt button to pause. Type `don_zombie help` for the command list.

## Sheriff props

| Prop | Encounter | How to contribute |
| --- | --- | --- |
| Pistol | Deputy Nick Soames & Earl | Automatic during the Zombie Slayer run |
| Badge | Mayor Ghost in Dreadsylvania | [Manual clan raid](#badge-and-moustache) |
| Moustache | Chester in Hobopolis | [Manual clan raid](#badge-and-moustache) |

### Pistol

Don Zombie remembers the clan you started with and quests while the hunters appear in sequence. It prioritizes the photo booth supply list, then the fake arrow-through-the-head and astronaut helmet if picks remain. It can take Towering Muscles early and spend remaining effect picks on Wild and Westy!

From level 8, the script keeps the list in your off-hand in zones where wanderers can appear. When the deputy arrives, it checks your clan and uses **Check for photo booth supplies** before attacking. A confirmed donation requires both a victory and the matching supply message.

On the **eXtreme Slope**, the list takes the slot needed by the McHugeLarge left pole. While the pistol is pending, Don Zombie uses the eXtreme scarf, snowboarder pants and eXtreme mittens together. If you have the skis but lack the regular outfit, the script tries other quests first. It can collect missing pieces if it runs out of other work. Once the off-hand is free, the full ski set takes priority again.

Use `don_zombie pistol` to see your local record. The script can only report encounters it observed and declarations you made. Check the booth for clan-wide progress.

| Status | What to do |
| --- | --- |
| `waiting` | Keep questing. Watch for the deputy after the earlier hunters. |
| `requested` or `primed` | Inspect the open fight in relay. The skill may already have fired. |
| `donated` | Continue. A manual label identifies a contribution you declared yourself. |
| `unlocked` | The clan has enough supplies. Continue without the list. |
| `unverified` | Check the session log and booth before deciding how to resume. |
| `waived` | You skipped the remaining pistol check for this ascension. |

If the deputy fight is open and the skill is still available, run `don_zombie check` with the list equipped before attacking. After a confirmed escape or loss, use `don_zombie retry` only if the deputy can still return. A defeated deputy cannot be retried this ascension.

### If you already donated

If you earned credit outside the script, finish any open encounter and run these commands in order.

```text
don_zombie pistol donated
don_zombie run
```

This tells Don Zombie to skip booth setup and release the off-hand. It grants no clan credit and preserves the recorded combat result. The declaration (`_manualPistolDonation`) expires at **rollover or ascension**, whichever comes first. Repeat it after rollover if you’re still in the same run. Use `don_zombie pistol off` to undo it early.

If you want to finish **without** contributing, `don_zombie waive` skips the check for the rest of this ascension. That decision lasts through rollover.

### Badge and moustache

Coordinate the boss fight with your clan. Don Zombie leaves dungeon access, combat and loot to you.

1. In the intended clan, turn off autoattack and run `don_zombie prep raid`. This can spend a prop pick and unequip a two-handed weapon. Check your gear and buffs.
2. Start the agreed fight manually. Run `don_zombie check` before attacking. The boss can act during that round.
3. Finish in relay and confirm the supply message yourself. Once the clan unlocks a prop, claim it separately at the booth with a prop pick.

## Speed settings

Before turn 60 on day one, Don Zombie checks storage for a mafia thumb ring, replica bat-oomerang, etched hourglass and Buddy Bjorn, in that order. It skips gear you already have on hand or equipped and stops after three pulls or when ten pulls remain. The smut orc keepsake box for the bridge, quest items, consumption and bedtime can all use the remaining pulls. The standard Ronin pull helpers use items already in storage.

The route prioritizes Insatiable Hunger, Plague Claws and Ravenous Pounce before finishing the Anger and Master trees. If you own any of the gear below, you can tune the route before your next run.

### Palindome and the Mega Gem

Stock **wet stew** and **stunt nuts** in Hagnk’s if you want to skip ingredient fights. Once Mr. Alarm asks for dinner, Don Zombie uses what you have. It cooks a bird rib with lion oil to make wet stew, then cooks wet stew with stunt nuts to make the quest bowl. If you already have the bowl, it goes straight to Mr. Alarm.

During Ronin the route can pull missing ingredients from storage. A pull of wet stew takes priority over pulling its two components. Without a usable pull, the route hunts whitesnakes for bird ribs and white lions for lion oil in Whitey’s Grove. It returns to the Palindome for ingredients only if it still needs stunt nuts.

If you have a legendary seal-clubbing club on hand, the script can spend **Club ’Em Across the Battlefield** charges in the Grove for an extra chance at a missing ingredient. It checks the drops after each fight. Once Mr. Alarm gives you the Mega Gem, Don Zombie checks that you’re wearing both the gem and the Talisman before challenging Dr. Awkward.

### Eternity Codpiece

Five massive gemstones are a good default because they improve item drops across several quests. Choose a mixed preset if a particular check slows you down.

| Command in aftercore | Target sockets | Bonus while worn |
| --- | --- | --- |
| `don_zombie prep` | 5 massive gemstones | +50% item drops |
| `don_zombie prep pool` | 3 massive gemstones, 2 giant pearls | +30% item drops, +2 pool skill |
| `don_zombie prep cold` | 3 massive gemstones, 2 glacial sapphires | +30% item drops, +4 cold resistance |
| `don_zombie prep init` | 3 massive gemstones, 2 big bumboozer marbles | +30% item drops, +22% initiative |

Append `sim` to preview any preset without changing gear, as in `don_zombie prep pool sim`. The preview shows the proposed sockets alongside an accessory simulation using your **current** gems and effects. It also checks the clan, booth, workshed, Blood Bath settings and potential pulls.

To load a preset, free the king and finish any open encounters first. Have the Codpiece in inventory or equipped, and the gems in inventory or already mounted. Prep keeps matching sockets, reports shortages and uses available substitutes. **Blood cubic zirconia, Peridot of Peril and Heartstone are free pulls.** Prep returns mounted copies to inventory so you can bring them separately.

Prep spends no turns or pulls and never buys gems. If verification fails, earlier changes can remain. Inspect the sockets in relay, refresh inventory and preview again. During the run, the Maximizer considers the Codpiece when its bonuses help, subject to required quest gear and the supply list.

### Heartstone

Don Zombie uses your unlocked [Heartstone](https://wiki.kingdomofloathing.com/Heartstone) buffs by default. Keep the Heartstone in inventory, wear it, or leave it in an available Eternity Codpiece. If needed, Don Zombie temporarily equips the source and restores the accessory afterward. It spends no pulls and leaves the sockets alone.

| Unlock | Effect | When Don Zombie casts it |
| --- | --- | --- |
| BUFF | Ultraheart, 25 turns of increased stats | When the effect expires, up to five casts a day |
| BUDS | Best Pals, 25 turns of extra familiar weight, experience and damage | When the effect expires and a familiar is out, up to five casts a day |
| LUCK | Lucky! | Once a day at most, when the route needs a clover adventure and you aren't already Lucky! |

Run `don_zombie heartstone` to see the source, remaining casts and active turns. Use `don_zombie heartstone off` to save all three skills for manual use and `don_zombie heartstone on` to resume. The setting persists for that character.

**Locked** means KoLmafia hasn't recorded the unlock. Don Zombie won't collect letters or use Heartstone combat skills. **Paused** means the script couldn't verify a skill or its result. Check the effect and daily counter in KoLmafia. The script skips that skill until rollover or your next ascension.

### Pegasus petasus

Don Zombie prefers the [Pegasus petasus](https://wiki.kingdomofloathing.com/Pegasus_petasus) by default for its first-round protection and chance at extra adventures. Keep the wearable hat in inventory or on your head. Don Zombie uses its passive effects only. It won’t buy one, spend a pull, open a package or cast Petasus Dash.

The preference applies when dressing for adventures, including free fights. Required hats and outfits, locked slots and your Autoscend hat override take priority. Don Zombie leaves the Maximizer alone for minimum requirements and specific elemental resistance goals. It favors the petasus again on the next ordinary adventure.

Run `don_zombie petasus` to check availability without changing gear. If KoLmafia doesn’t recognize the hat, update KoLmafia. Use `don_zombie petasus off` to remove the bonus or `don_zombie petasus on` to restore it. This setting carries over between ascensions for that character. With the bonus off, the Maximizer can still choose the hat on its own.

### Congressional Medal of Insanity

If the Maximizer keeps taking off your medal, run `don_zombie medal on` before resuming. Don Zombie will request it when dressing for adventures, including free tentacle fights. Bring the medal yourself. This setting never buys or pulls one.

The medal needs a free accessory slot. Required gear, locked slots and explicit exclusions take priority. Special outfits, stat checks and pajamas can still change your accessories. Use `don_zombie medal` to check the setting and see whether the medal is worn, available or missing.

Use `don_zombie medal off` to release the request. It also expires at your next ascension and leaves Autoscend’s accessory overrides alone.

### Workshed

With automatic selection, an empty workshed gets the **model train set** first. If you don’t have a usable train in inventory, Don Zombie looks for **Hell’s Bell Choir** before leaving the remaining choices to Autoscend. An explicit `auto_workshed` setting takes priority. Don Zombie never buys, pulls or unboxes either item.

#### Hell’s Bell Choir

Leave the unboxed Choir in inventory or install it yourself. With `train auto` or `train brains`, Don Zombie checks the Choir when you start or resume a run, before the daily free fights. It installs one only if the shed is empty and the daily change is available. It can also tune an installed Choir if you’ve already used that change.

Don Zombie selects **Muscle substats** and keeps your demon selection. It checks the result in the workshed before continuing. If it can’t confirm the setting, check the Choir in the relay browser or disable the fallback to resume.

Use `don_zombie bells` to see the current plan without changing anything. Use `don_zombie bells off` to manage the Choir yourself and `don_zombie bells auto` to restore the default. The setting persists per character. Neither command changes the workshed immediately.

#### Model train set

For up to **three hunter brains** from one hunter, aim for the hunter fight on Coal Hopper and the next combat on Trackside Diner. The hunter drops one brain and the powered Diner can copy it twice. An earlier drop can also work if no other eligible food replaces it. The planner targets hunter brains for their skill points. It treats boss brains as food only.

| Command | Train behavior |
| --- | --- |
| `don_zombie train` | Show upcoming stations, cooldown, pending drop and observed copies and triples. |
| `don_zombie train auto` | Default. Favor the Diner while you have more stomach space than hunter brains. Otherwise favor Muscle or needed bridge parts from level 11. |
| `don_zombie train brains` | Keep coal before the Diner even when full. Allow earlier Tavern work between hunters. |
| `don_zombie train off` | Leave the track and quest order alone. Prevent automatic installation or replacement of a train. |
| `don_zombie train stock` | Use Autoscend’s workshed, track and routing decisions. |

The mode persists in `donZ_trainMode` and takes effect when you run. Both `off` and `stock` disable Don Zombie’s Choir fallback.

An ordinary food drop can replace a pending hunter brain. A track change locks the layout for **40 train advances**. While protecting a hunter drop, the route favors available quests with no ordinary food drops, even if you’ve eaten the original brain. It adds no filler fights. Timing depends on wanderers and other drops, so triples are never guaranteed. Two copies and one triple describe **three brains total** from that sequence.

### Blood Bath

When Autoscend requests more Monster Level (ML), Don Zombie can cast [BCZ: Blood Bath](https://wiki.kingdomofloathing.com/BCZ:_Blood_Bath) using a blood cubic zirconia in inventory, equipped or mounted in an available Codpiece. It restores any borrowed accessory slot and leaves the supply list alone.

For 30 adventures, Bloodbathed gives +5 ML per level (up to +75), +100% weapon damage and +5% combat frequency. The first three casts cost 11, 23 and 37 Muscle substats. Casts four and five require level 10 and cost another 110 and 230 respectively.

- `don_zombie ml` shows the source, current bonus, duration, next cost and any block.
- `don_zombie ml auto` restores the default cap of three casts per day. Use `don_zombie ml 2` to set a different cap from 0 to 5.
- `don_zombie ml off` prevents new casts. Any active effect runs its course.

The cap persists in `donZ_bczMaxCasts`. Manual casts count toward it. The script protects your current level and checks the requested target and `auto_MLSafetyLimit` (default 150) before casting. It skips routine casts while seeking noncombats, on the eXtreme Slope or when your horde is empty. A forced noncombat blocks even an explicit quest request for high ML.

### Optional Shadow Rifts

Normal runs skip the pay phone, Shadow Rifts and lodestone use. You can leave Rufus’s quest unfinished. The tower fight against Your Shadow proceeds normally.

Use `don_zombie rift` to inspect the quest, entrance and Shadow Affinity. To attempt a single batch of free fights, use `don_zombie rift free`. This requires a recorded run, autoattack off, active Shadow Affinity, no lodestone and an existing artifact or items quest. Choose the entrance yourself. For an items quest, it must offer the requested drop.

Equip enough accuracy and elemental weapon damage first. The script estimates a three-hit kill against every local opponent, uses ordinary attacks only and stops after four attacks or if damage stalls. Watch the first fight. The batch stops at the initial Affinity duration or 11 attempts, whichever is shorter. It also checks for unexpected turn, adventure or horde costs after each fight. It cannot reverse a cost already incurred. Handle entity quests, the Labyrinth and turn-ins in relay.

## Resuming a run

Start with `don_zombie status`. It shows the current character, clan, pulls, pistol record, completed and open Council quests, and tower stage. The bedtime summary also lists completed Council quests through level 12. Finish any open fight or choice in relay, then repeat your usual run command. The script can leave the Trick-or-Treating overview (choice 804) by itself.

### Low HP in combat

If Autoscend has tried its last attack and your HP is below 30%, Don Zombie can try **one more weapon attack**. The monster’s estimated HP must be at most 75% of the smaller HP loss from the last two consecutive weapon attacks. This rule skips hunters, bosses, Shadow Rifts and highly resistant monsters.

The extra swing costs no horde, but a miss can still get you beaten up. If the fight stays open, check it in relay before resuming. If high ML keeps causing trouble, `don_zombie ml off` prevents further Blood Bath casts.

### Adventures left at bedtime

A nightcap can add turns and put you over the drinking limit in the same action. Check the fullness and drunkenness line in `don_zombie status`. If you’re over the limit, those turns will have to wait. If bedtime adds turns and you’re still at or below the limit, Don Zombie resumes questing when your adventure total exceeds your reserve and no rollover or daily stop applies.

If all tasks decline with playable turns left, Don Zombie shows the open quests and skips bedtime and mail cleanup. The optional Kramco Sausage Goblin fight can appear in the debug log even though Zombie Slayers skip magical sausages.

### Quest and gear stops

| What you see | What to check |
| --- | --- |
| Supply list conflicts with equipment | Use a one-handed weapon. The script protects the list over other off-hand gear. Resolve a pending deputy elsewhere before entering the Boiler Room with the unstable fulminate. |
| War active with no eligible task | Check the uniform, sidequest owners, flyer ML and battlefield count in `status`. Either side can close a sidequest. Only your side’s victories increase kills per battle. Keep the recorded credit intact. |
| War finished but the tower is locked | Look for an unfinished Council quest. At MacGuffin `step2`, check Shen, Ron, the Talisman and the Staff pieces. The route refreshes missing Copperhead progress and can reread your diary once per run command. If that fails, inspect the quest log in relay. |
| Waiting for the Mega Gem | Check the ingredient counts in `don_zombie status`. After eight attempts without the needed drop, the route pauses. Check banishes and item drops, then resume with `don_zombie run`. If you cooked the bowl or got the gem manually, the route picks up there. |
| Candy house failed to start a fight | Finish any pending encounter and resume. The script skips the remaining houses until you run it again and never spends five turns to change blocks. |
| Blood Bath cast uncertain | Check `don_zombie ml` and the session log. The script waits for the cast counter to advance or rollover before trying again. |

If the Arena alone blocks the battlefield, the route looks for useful flyer fights. It can take a scaling fight when the estimated savings justify it. Missing flyers, no suitable fight or two attempts without flyer progress send it back to the battlefield for one encounter. Three consecutive battlefield encounters without confirmed progress stop the run for review.

## Updates

For a Git installation, run these commands while idle.

```text
git update donCannoli-burns-don_zombie
don_zombie test
don_zombie status
```

The offline tests check script logic. Watch the first live run, especially the deputy fight. Don Zombie temporarily uses KoLmafia’s `spadingScript` slot to observe combat. Autoscend restores settings on normal exits and handled aborts. After a client crash, check that your usual scripts are back in place.

Use KoLmafia’s script manager to remove a Git installation. Back up local edits before switching methods. Character preferences use `donZ_`, `_donZ_` and `_manualPistolDonation`.

### Other installation methods

<details>
<summary>Standalone Python installer or manual copy</summary>

Install Autoscend and its dependencies first. Download [install_don_zombie.py](install_don_zombie.py), then run it with Python 3 in a terminal. Point `--scripts` at the directory containing `autoscend.ash`.

```bash
python3 ~/Downloads/install_don_zombie.py --scripts ~/.kolmafia/scripts
```

Add `--check` for a dry run. The installer uses local files, needs no additional packages and leaves Autoscend’s originals in place. If it reports a missing dependency, check that both C2T scripts are installed. If it reports an unexpected version, check compatibility before continuing. Rerun the installer after an Autoscend update.

For a manual copy, use the [tested Autoscend revision](https://github.com/loathers/autoscend/tree/4ab529d119c2c3fe5b96d45d4cbb2f51f53d90ef). Copy [don_zombie.ash](scripts/don_zombie.ash) and the complete [donz directory](scripts/donz/) into KoLmafia’s scripts folder. Keep the directory structure.

Run `don_zombie test` in the gCLI after either installation. To uninstall or switch to Git, move only `scripts/don_zombie.ash` and `scripts/donz/` out of the KoLmafia directory while idle.

</details>

## Further reading and license

- [Zombie Slayer](https://wiki.kingdomofloathing.com/Zombie_Slayer) · [Path strategy](https://wiki.kingdomofloathing.com/Zombie_Slayer/Strategy) · [Behind the Gash](https://wiki.kingdomofloathing.com/Behind_the_Gash)
- [Check for photo booth supplies](https://wiki.kingdomofloathing.com/Check_for_photo_booth_supplies) · [Train stations](https://wiki.kingdomofloathing.com/Play_with_your_train)
- [Decorate Your Eternity Codpiece](https://wiki.kingdomofloathing.com/Decorate_Your_Eternity_Codpiece) · [Loathers’ Codpiece analysis](https://loathers.net/analysis/2026-01-eternity-codpiece/)

Don Zombie is an independent adaptation of [Autoscend](https://github.com/loathers/autoscend) by its contributors, based on sl_ascend and cc_ascend. It changes the entry point, quest routing, resource priorities, equipment, combat, clan supply tracking and end-of-run behavior. Distributed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). See [LICENSE.txt](LICENSE.txt).
