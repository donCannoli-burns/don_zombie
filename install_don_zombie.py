#!/usr/bin/env python3
"""Install Don Zombie from an existing KoLmafia Autoscend checkout. Python 3, no downloads."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import tempfile

# Local adaptation of loathers/autoscend. CC BY-NC-SA 4.0.
# https://github.com/loathers/autoscend | https://creativecommons.org/licenses/by-nc-sa/4.0/
SRC = {
'dz_bells.ash': r"""// The fallback uses only the unboxed workshed item. Keep older Mafia builds loadable.
item dz_choir() { return to_item(12397); }
string dz_bells_mode() {
    string mode = get_property("donZ_bellsMode");
    return mode == "" || mode == "auto" ? "auto" : "off";
}
string dz_bells_plan(string mode, string shed, boolean enabled, item installed, boolean used, boolean train, boolean choir) {
    if (!enabled) return "disabled";
    if (mode != "auto" && mode != "brains") return "train mode " + mode;
    if (shed != "" && to_lower_case(dz_trim(shed)) != "auto") return "auto_workshed = " + shed;
    if (installed != $item[none]) return to_int(installed) == 12397 ? "tune" : "keeping " + installed;
    if (used) return "workshed change already used";
    if (train) return "train takes priority";
    return choir ? "install" : "no usable Choir in inventory";
}
string dz_bells_action() {
    item choir = dz_choir();
    if (choir == $item[none]) return "update KoLmafia for Choir support";
    if (!have_workshed()) return "workshed unavailable";
    return dz_bells_plan(dz_train_mode(),get_property("auto_workshed"),dz_bells_mode() == "auto",
        get_workshed(),get_property("_workshedItemUsed").to_boolean(),canSetWorkshed($item[model train set]),canSetWorkshed(choir));
}
boolean dz_bells_muscle(string bits) {
    return find(create_matcher("^0001[01]{3}$",bits));
}
void dz_bells_status() {
    string info = "Hell's Bell Choir | " + dz_bells_mode();
    if (my_id().to_int() > 0) {
        string plan = dz_bells_action();
        boolean installed = get_workshed() != $item[none] && get_workshed() == dz_choir();
        if (installed) info += dz_bells_muscle(get_property("hellsBellChoirBells")) ? " | Muscle active" : " | installed";
        else if (dz_choir() != $item[none] && item_amount(dz_choir()) > 0) info += " | in inventory";
        if (plan == "install") plan = "install and select Muscle on run";
        if (plan == "tune") plan = "keep Muscle selected on run";
        info += " | " + plan;
    }
    print(info);
}
// Choice 1643 stores the passive in the upper four bits and the demon in the low three.
int dz_bells_value(string page) {
    matcher value = create_matcher('<div id="hb" data-value="([0-9]{1,3})"',page);
    if (!find(value)) return -1;
    int n = to_int(group(value,1));
    return n < 128 ? n : -1;
}
int dz_bells_target(int current) {
    return current < 0 || current > 127 ? -1 : 8 + current % 8;
}
void dz_idle();
int dz_bells_read() {
    string page = visit_url("campground.php?action=workshed");
    if (!handling_choice() || last_choice() != 1643 || get_workshed() != dz_choir())
        abort("[Don Zombie] Expected Hell's Bell Choir controls. Check the workshed in relay.");
    return dz_bells_value(page);
}
void dz_bells_setup() {
    if (!dz_softcore_zombie()) return;
    string plan = dz_bells_action();
    if (plan != "install" && plan != "tune") return;
    if (plan == "tune" && dz_bells_muscle(get_property("hellsBellChoirBells"))) return;
    dz_guard();
    dz_idle();
    if (plan == "install") {
        print("[Don Zombie] No train available. Installing Hell's Bell Choir for Muscle.", "blue");
        if (!use(1,dz_choir()) || get_workshed() != dz_choir())
            abort("[Don Zombie] Could not confirm Choir installation. Check your workshed before resuming.");
        dz_idle();
    }
    // Read the current demon from the game before changing the passive, even on a fresh install.
    int current = dz_bells_read();
    int target = dz_bells_target(current);
    if (target >= 0 && current != target) {
        run_choice(1,"bells=" + target);
        if (handling_choice() && last_choice() == 1643) visit_url("main.php");
        dz_idle();
        // Mafia can record the submitted value even on rejection. Verify the server's value.
        current = dz_bells_read();
    }
    visit_url("main.php");
    dz_idle();
    if (target < 0 || current != target || !dz_bells_muscle(get_property("hellsBellChoirBells")))
        abort("[Don Zombie] Could not confirm Muscle on Hell's Bell Choir. Check it in relay or use don_zombie bells off.");
    print("[Don Zombie] Hell's Bell Choir confirmed | Muscle substats | demon selection preserved", "green");
}
""",
'dz_candy.ash': r"""// Counting free fights must never open the town map. KoLmafia tracks
// unvisited dark houses as uppercase D and marks a selection before reply.
boolean dz_block_valid(string block) {
    return find(create_matcher("^[DdLlSs]{12}$",block));
}
int dz_dark_houses(string block) {
    if (!dz_block_valid(block)) return 0;
    int n = 0;
    matcher dark = create_matcher("D",block);
    while (find(dark)) n++;
    return n;
}
boolean dz_block_paused = false;
int dz_candy_left() {
    if (dz_block_paused || !auto_is_valid($item[map to a candy-rich block])) return 0;
    if (!get_property("_mapToACandyRichBlockUsed").to_boolean())
        return item_amount($item[map to a candy-rich block]) > 0 ? 5 : 0;
    return dz_dark_houses(get_property("_trickOrTreatBlock"));
}
// Require a live link, the right kind of house and an unused matching slot.
// A cached layout alone is insufficient to send a house selection.
int dz_house(string page, string block, string kind) {
    if (!dz_block_valid(block) || !(kind == "D" || kind == "L" || kind == "S")) return -1;
    string image = kind == "S" ? "starhouse" : "house_" + to_lower_case(kind);
    for i from 0 to 11 {
        if (substring(block,i,i+1) != kind) continue;
        if (find(create_matcher("whichhouse="+i+"['\"]?[^0-9>]*>\\s*<img[^>]*?/"+image+"[0-9]*\\.gif",page))) return i;
    }
    return -1;
}
string dz_block_page() {
    string page = visit_url("place.php?whichplace=town&action=town_trickortreat");
    if (handling_choice() && last_choice()==804 && current_round()==0 && dz_block_valid(get_property("_trickOrTreatBlock"))) return page;
    return "";
}
boolean dz_pause_block(string reason) {
    dz_block_paused = true;
    dz_resume_idle();
    print("[Don Zombie] Skipping further candy houses this invocation. " + reason,"red");
    return false;
}
string dz_knock(int house) {
    if (!handling_choice() || !dz_can_leave_block(last_choice(),current_round(),in_multi_fight(),choice_follows_fight(),fight_follows_choice()) || house<0 || house>11)
        abort("[Don Zombie] Candy house no longer available. Check relay.");
    return visit_url("choice.php?whichchoice=804&option=3&whichhouse="+house+"&pwd");
}
boolean dz_candy_block() {
    if (dz_block_paused || !auto_is_valid($item[map to a candy-rich block])) return false;
    boolean fresh = !get_property("_mapToACandyRichBlockUsed").to_boolean();
    string block = get_property("_trickOrTreatBlock");
    if (fresh && item_amount($item[map to a candy-rich block]) < 1) return false;
    if (!fresh && (!dz_block_valid(block) || !find(create_matcher("[DLS]",block)))) return false;
    dz_guard();
    dz_resume_idle();
    string suit = candyBlockOutfit("treat");
    if (suit == "") return dz_pause_block("No usable costume.");
    if (fresh || find(create_matcher("[LS]",block))) {
        if (!is_wearing_outfit(suit) && !outfit(suit)) return dz_pause_block("Could not wear the costume.");
        if (fresh) {
            string old = get_property("choiceAdventure804");
            try {
                set_property("choiceAdventure804",2);
                use(1,$item[map to a candy-rich block]);
            } finally {
                set_property("choiceAdventure804",old);
            }
            dz_resume_idle();
            if (!get_property("_mapToACandyRichBlockUsed").to_boolean()) return dz_pause_block("Map use unconfirmed.");
        }
        string page = dz_block_page();
        boolean [int] visited;
        for attempt from 1 to 12 {
            block = get_property("_trickOrTreatBlock");
            int house = dz_house(page,block,"L");
            boolean star = house < 0;
            if (star) house = dz_house(page,block,"S");
            if (house < 0) break;
            if (visited contains house) return dz_pause_block("House still offered after selection.");
            visited[house] = true;
            page = dz_knock(house);
            if (star && handling_choice() && last_choice()==806 && current_round()==0) page = run_choice(2);
            if (!handling_choice() || last_choice()!=804) {
                dz_idle();
                page = dz_block_page();
            }
        }
        dz_resume_idle();
        if (dz_candy_left()==0) return count(visited)>0;
    }

    // Pre-adventure can use A Zombie Master's Bait (or other choices).
    // Finish it BEFORE opening 804. Never post a house to the old page.
    set_property("nextAdventure",$location[Noob Cave]);
    if (!autoOutfit(suit)) return dz_pause_block("Could not reserve the costume.");
    if (!cli_execute("call donz/dz_pre.ash")) abort("[Don Zombie] Candy fight preparation failed.");
    dz_guard();
    dz_resume_idle();
    if (!is_wearing_outfit(suit)) return dz_pause_block("Costume changed during preparation.");
    remove_property("_auto_combatState");
    set_property("auto_diag_round",0);
    string page = dz_block_page();
    int house = dz_house(page,get_property("_trickOrTreatBlock"),"D");
    if (house < 0) return dz_pause_block("No live dark house available.");
    print("[Don Zombie] Trick-or-Treating at dark house " + house + ".", "blue");
    dz_knock(house);
    if (current_round() < 1 && !fight_follows_choice())
        return dz_pause_block("No confirmed fight. Leaving the map for manual use.");
    run_combat("auto_combatHandler");
    if (choice_follows_fight() && !handling_choice() && current_round()==0 && !in_multi_fight())
        visit_url("choice.php?forceoption=0");
    dz_resume_idle();
    cli_execute("auto_post_adv");
    return true;
}
""",
'dz_cod.ash': r"""// A plan is a multiset. Keep matches in their original sockets, including
// duplicates, and fill empty slots before displacing unrelated gems.
slot dz_socket(int n) { return to_slot("codpiece" + n); }
item [int] dz_mounted() {
    item [int] gems;
    for i from 1 to 5 gems[i] = equipped_item(dz_socket(i));
    return gems;
}
boolean dz_separate(item gem) {
    return $items[blood cubic zirconia,Peridot of Peril,Heartstone] contains gem;
}
item dz_mix(string profile) {
    switch (profile) {
        case "pool": return $item[giant pearl];
        case "cold": return $item[glacial sapphire];
        case "init": return $item[big bumboozer marble];
    }
    return $item[massive gemstone];
}
int dz_copies(item [int] gems, item it) {
    int n = 0;
    foreach i,gem in gems if (gem == it) n++;
    return n;
}
item [int] dz_plan_cod(string profile, item [int] current, int [item] loose) {
    int [item] wanted;
    item [int] priority;
    item [int] result;
    item mix = dz_mix(profile);
    priority[0] = mix;
    priority[1] = $item[massive gemstone];
    priority[2] = $item[giant pearl];
    priority[3] = $item[glacial sapphire];
    priority[4] = $item[big bumboozer marble];
    int left = 5;
    foreach k,it in priority {
        int limit = k == 0 && it != $item[massive gemstone] ? 2 : left;
        int n = min(limit,loose[it]+dz_copies(current,it)-wanted[it]);
        wanted[it] += n;
        left -= n;
    }
    for i from 1 to 5 {
        item it = current[i];
        if (wanted[it] > 0) {
            result[i] = it;
            wanted[it] -= 1;
        }
    }
    // An automatic pull in a socket goes back into inventory even if
    // there is no replacement. Keep other spares if inventory runs out.
    for pass from 1 to 2 {
        for i from 1 to 5 {
            if (result contains i) continue;
            if (pass == 1 && current[i] != $item[none] && !dz_separate(current[i])) continue;
            result[i] = dz_separate(current[i]) ? $item[none] : current[i];
            foreach k,it in priority {
                if (wanted[it] < 1) continue;
                result[i] = it;
                wanted[it] -= 1;
                break;
            }
        }
    }
    return result;
}
float dz_cod_mod(item [int] gems, string mod) {
    float value = numeric_modifier($item[The Eternity Codpiece],mod);
    foreach i,it in gems if (it != $item[none]) value += numeric_modifier("EternityCodpiece:"+it,mod);
    return value;
}
string dz_cod_stats(item [int] gems) {
    string result = "";
    foreach mod in $strings[Item Drop,Pool Skill,Cold Resistance,Initiative,Monster Level,Spooky Resistance,Familiar Weight,Adventures] {
        float value = dz_cod_mod(gems,mod);
        if (value != 0) result += " | " + mod + " +" + value.to_int() + ((mod == "Item Drop" || mod == "Initiative") ? "%" : "");
    }
    return "All attributes +5" + result;
}
boolean dz_cod_available() {
    item cod = $item[The Eternity Codpiece];
    return have_equipped(cod) || item_amount(cod) > 0;
}
boolean dz_cod_in_run() {
    return dz_current() && my_path() == $path[Zombie Slayer] && !in_hardcore() &&
        !get_property("kingLiberated").to_boolean() && dz_cod_available() && auto_can_equip($item[The Eternity Codpiece]);
}
boolean dz_has_goal(string req, string goal) {
    // Avoid negative objectives, e.g. -item, or names inside an equip clause.
    return find(create_matcher("(?i)(?:^|,)\\s*\\+?\\s*(?:[0-9]*\\.?)?[0-9]*\\s*(?:" + goal + ")(?:\\s|,|$)",req));
}
string dz_cod_bonus(string req, item [int] gems) {
    if (contains_text(to_lower_case(req),"eternity codpiece") || contains_text(req,"12067")) return req;
    // Mafia calculates the actual gem modifiers in the final loadout. A small
    // bonus gets the accessory into consideration without counting them twice.
    boolean relevant =
        (dz_has_goal(req,"item(?: drop)?") && dz_cod_mod(gems,"Item Drop") > 0) ||
        (dz_has_goal(req,"ini|init|initiative|combat initiative") && dz_cod_mod(gems,"Initiative") > 0) ||
        (dz_has_goal(req,"pool skill") && dz_cod_mod(gems,"Pool Skill") > 0) ||
        (dz_has_goal(req,"ml|monster level") && dz_cod_mod(gems,"Monster Level") > 0) ||
        (dz_has_goal(req,"familiar weight|familiar wt|fam weight") && dz_cod_mod(gems,"Familiar Weight") > 0) ||
        (dz_has_goal(req,"adv|adventures") && dz_cod_mod(gems,"Adventures") > 0);
    if (!relevant && dz_has_goal(req,"(?:all|cold|hot|sleaze|spooky|stench) res(?:istance)?")) {
        foreach elem in $strings[cold,hot,sleaze,spooky,stench]
            if (dz_has_goal(req,"(?:all|"+elem+") res(?:istance)?") && dz_cod_mod(gems,elem+" Resistance") > 0) relevant = true;
    }
    return relevant ? req + ", +1bonus The Eternity Codpiece" : req;
}
string dz_cod_max(string req) {
    if (!dz_cod_in_run()) return req;
    return dz_cod_bonus(req,dz_mounted());
}
void dz_cod_status() {
    if (!dz_cod_available()) {
        print("Eternity Codpiece unavailable in inventory or equipped.");
        return;
    }
    item [int] gems = dz_mounted();
    string list = "";
    foreach i,it in gems list += (i==1 ? "" : " / ") + it;
    print("Codpiece " + (have_equipped($item[The Eternity Codpiece]) ? "worn" : "in inventory") + " | " + list);
    print("Codpiece bonuses | " + dz_cod_stats(gems));
}
""",
'dz_combat.inc': r"""    if (round > 0 && combat_status_check("(dzFinish)"))
        abort("[Don Zombie] The last attack did not finish " + enemy + ". Check HP and finish in relay.");
    // The deputy must be checked BEFORE the combat directive, pickpocket, free kills or damage.
    if (enemy.id == 1220 && !dz_done(dz_state())) {
        if (!dz_current() || get_auto_attack() != 0 || get_clan_id() != get_property("donZ_clan").to_int() || get_clan_id() <= 0)
            abort("[Don Zombie] Unsafe deputy fight. Check clan and autoattack in relay.");
        if (dz_state() == "waiting") {
            if (!dz_armed() || !combat_skill_available($skill[Check for photo booth supplies]))
                abort("[Don Zombie] No supply skill! Do not kill the deputy. Run away in relay and equip the list before the rematch.");
            set_property("auto_combatDirective","");
            dz_record("requested");
            return useSkill($skill[Check for photo booth supplies],true);
        }
        if (dz_state() == "requested") dz_record(dz_next("requested", text));
        if (dz_state() != "primed" && dz_state() != "unlocked")
            abort("[Don Zombie] Supply check unconfirmed. Combat left open in relay.");
    }
    if (enemy.id >= 1214 && enemy.id <= 1220) {
        // Win every link in the hunter chain. Skip copying, banishing, replacing and escaping.
        set_property("auto_combatDirective","");
        if (round > 23 || my_hp() <= 0) abort("[Don Zombie] Hunter combat needs manual attention.");
        if (round == 0 && enemy.id != 1220 && zombieSlayer_canInfect(enemy) && canUse($skill[Infectious Bite]) && canSurvive(4.0))
            return useSkill($skill[Infectious Bite]);
        string kill = auto_combatDefaultStage5(round, enemy, text);
        if (kill == "") abort("[Don Zombie] No reliable hunter attack. Finish in relay.");
        return kill;
    }
    if (dz_grove_club && round == 0 && my_location() == $location[Whitey's Grove] &&
        get_property("auto_combatDirective") == "" && have_equipped($item[legendary seal-clubbing club]) &&
        get_property("_clubEmBattlefieldUsed").to_int() < 5 && combat_skill_available($skill[Club 'Em Across the Battlefield]) &&
        canUse($skill[Club 'Em Across the Battlefield],true)) {
        monster target = dz_grove_victim(enemy,item_amount($item[bird rib]) > 0,item_amount($item[lion oil]) > 0);
        if (target != $monster[none]) {
            set_property("choiceAdventure1589","1&victim=" + target.id);
            return useSkill($skill[Club 'Em Across the Battlefield],true);
        }
    }
""",
'dz_core.ash': r"""// Don Zombie | Shared state. No adventure or network actions at import.
string dz_run_key() {
    return my_id() + "/" + my_ascensions();
}
boolean dz_current() {
    return get_property("donZ_run") == dz_run_key();
}
string dz_saved_pistol() {
    if (!dz_current()) return "waiting";
    return get_property("donZ_pistol");
}
// Both custom preferences are daily. Bind them to the character, ascension
// and game day as well, since a second ascension can start before rollover.
string dz_pistol_scope() {
    return dz_run_key() + "/" + my_daycount();
}
void dz_clear_manual_pistol() {
    remove_property("_manualPistolDonation");
    remove_property("_donZ_manualPistolScope");
}
boolean dz_softcore_zombie() {
    return my_id().to_int() > 0 && my_path() == $path[Zombie Slayer] &&
        my_class() == $class[Zombie Master] && !in_hardcore() && !get_property("kingLiberated").to_boolean();
}
boolean dz_manual_pistol() {
    if (!get_property("_manualPistolDonation").to_boolean() || my_id().to_int() <= 0) return false;
    string scope = get_property("_donZ_manualPistolScope");
    // A raw gCLI "set" has no companion key until the first script read.
    if (scope == "" && dz_softcore_zombie()) {
        scope = dz_pistol_scope();
        set_property("_donZ_manualPistolScope",scope);
    }
    if (scope != dz_pistol_scope()) {
        dz_clear_manual_pistol();
        return false;
    }
    return true;
}
string dz_effective_pistol(string saved, boolean manual) {
    if (manual && saved != "unlocked") return "donated";
    return saved;
}
string dz_state() {
    return dz_effective_pistol(dz_saved_pistol(),dz_manual_pistol());
}
string dz_pistol_note() {
    return dz_state() != dz_saved_pistol() ? " | manual declaration until rollover or ascension" : "";
}
boolean dz_done(string s) {
    return s == "donated" || s == "unlocked" || s == "waived";
}
boolean dz_window(int level, boolean wandering, string state) {
    return level >= 8 && wandering && !dz_done(state);
}
boolean dz_armed() {
    return equipped_item($slot[off-hand]) == $item[photo booth supply list];
}
boolean dz_have_list() {
    return dz_armed() || item_amount($item[photo booth supply list]) > 0;
}
string dz_trim(string value) { return replace_all(create_matcher("^ +| +$",value),""); }
// Local to the pre-adventure hook, only after verifying the actual off-hand.
item dz_locked_offhand = $item[none];
boolean dz_list_conflict(slot target, item candidate) {
    return target == $slot[off-hand] || (target == $slot[weapon] && weapon_hands(candidate) > 1);
}
string dz_list_goals(string req, boolean locked) {
    if (!locked) return req;
    // finalizeMaximize can append a tentative off-hand after autoForceEquip.
    // Stat-gain and HP/MP simulations also build fresh goals without slot locks.
    string keep = "";
    foreach i,part in split_string(req,",") {
        string term = dz_trim(part);
        if (term == "" || ($strings[-off-hand,1hand,1handed] contains to_lower_case(term))) continue;
        matcher force = create_matcher("(?i)^\\+?equip\\s+(.+)$",term);
        if (find(force)) {
            item it = to_item(group(force,1));
            if (dz_list_conflict(it.to_slot(),it)) continue;
        }
        keep += term + ",";
    }
    return keep + "-off-hand,1hand";
}
string dz_plain(string page) {
    page = replace_all(create_matcher("(?s)<[^>]*>", page), " ");
    return dz_trim(replace_all(create_matcher("\\s+", replace_string(to_lower_case(page), "&nbsp;", " ")), " "));
}
boolean dz_enough(string t) {
    return contains_text(t, "already gathered enough supplies");
}
boolean dz_primed(string t) {
    return contains_text(t, "scrounging") && contains_text(t, "photo booth") && contains_text(t, "supplies");
}
boolean dz_receipt(string t, string prop) {
    return find(create_matcher("you found those [^.!?]{0,65}" + prop + "[^.!?]{0,28} supplies for the clan photo booth", t));
}
int dz_hunter_level(int id) {
    if (id >= 1214 && id <= 1227) return id - 1212;
    return 0;
}
string dz_next(string old, string page) {
    if (dz_done(old)) return old;
    string t = dz_plain(page);
    boolean won = contains_text(page, "<!--WINWINWIN-->");
    if (dz_enough(t)) return "unlocked";
    if (won) {
        if (dz_receipt(t,"pistol")) return "donated";
        return "unverified";
    }
    if (contains_text(page, "<!--LOSELOSELOSE-->")) return "waiting";
    if (dz_primed(t)) return "primed";
    return old;
}
void dz_record(string state) {
    if (state == dz_state()) return;
    set_property("donZ_pistol",state);
    set_property("donZ_turn",my_turncount());
    if (state == "donated") print("[Don Zombie] Sheriff pistol supplies confirmed for clan #" + get_property("donZ_clan") + " (+2%). Quest routing continues.", "green");
    else if (state == "unlocked") print("[Don Zombie] The clan already has enough Sheriff pistol supplies.", "green");
    else if (state == "unverified") print("[Don Zombie] No confirmed pistol contribution. Check the combat log and the booth.", "red");
    else print("[Don Zombie] Pistol status = " + state, "blue");
}
void dz_guard() {
    if (!dz_current() || my_path() != $path[Zombie Slayer] || in_hardcore() || get_property("kingLiberated").to_boolean())
        abort("[Don Zombie] Only an active Softcore Zombie Slayer run is supported.");
    if (get_auto_attack() != 0) abort("[Don Zombie] Turn off autoattack first. Use autoattack 0 in the gCLI.");
    if (dz_done(dz_state())) return;
    if (get_clan_id() <= 0 || get_clan_id() != get_property("donZ_clan").to_int())
        abort("[Don Zombie] Return to the pinned clan #" + get_property("donZ_clan") + " before resuming.");
    if (dz_state() != "waiting")
        abort("[Don Zombie] Pistol result needs review. Check the fight in relay and clan booth. Use don_zombie retry only if still eligible, or waive to finish without verified credit.");
}
string dz_field_uniform(location where) {
    if (where == $location[The Battlefield (Frat Uniform)]) return "Frat Warrior Fatigues";
    if (where == $location[The Battlefield (Hippy Uniform)]) return "War Hippy Fatigues";
    return "";
}
void dz_check_gear(location where) {
    dz_guard();
    string uniform = dz_field_uniform(where);
    if (uniform != "" && !is_wearing_outfit(uniform))
        abort("[Don Zombie] Battlefield gear changed during preparation. Check " + uniform + " before resuming.");
    if (dz_locked_offhand == $item[unstable fulminate] && equipped_item($slot[off-hand]) != dz_locked_offhand)
        abort("[Don Zombie] The unstable fulminate came off before the Boiler Room. Check gear before resuming.");
    if (!dz_window(my_level(),where.wanderers,dz_state()) || dz_armed()) return;
    // Repair a late swap once, only when this hook already secured the list.
    // Never undo an incompatible quest loadout or proceed on an equip result alone.
    if (dz_locked_offhand == $item[photo booth supply list] && where != $location[The Haunted Boiler Room] &&
        weapon_hands(equipped_item($slot[weapon])) <= 1 && item_amount($item[photo booth supply list]) > 0) {
        print("[Don Zombie] Restoring the supply list after a late gear change at " + where + ".", "blue");
        if (equip($slot[off-hand],$item[photo booth supply list]) && dz_armed()) return;
    }
    abort("[Don Zombie] Could not verify the supply list at " + where + ". Weapon " +
        equipped_item($slot[weapon]) + " | off-hand " + equipped_item($slot[off-hand]) + ". Check gear before resuming.");
}
string dz_class_name(string code) {
    switch (code) {
        case "sc": return "Seal Clubber";
        case "tt": return "Turtle Tamer";
        case "pm": return "Pastamancer";
        case "sa": return "Sauceror";
        case "db": return "Disco Bandit";
        case "at": return "Accordion Thief";
    }
    return "";
}
int dz_class_option(string [int] choices, string goal) {
    string aim = to_lower_case(goal);
    int matches = 0;
    int answer = 0;
    foreach n,v in choices {
        string label = replace_all(create_matcher("[^a-z ]", dz_plain(v)), "");
        label = dz_trim(replace_all(create_matcher("^(a|an) +",dz_trim(label)), ""));
        if (aim != "" && label == aim) {
            answer = n;
            matches += 1;
        }
    }
    if (matches == 1) return answer;
    if (count(choices) == 1) {
        foreach n,v in choices {
            string clean = replace_all(create_matcher("[^a-z]",dz_plain(v)), "");
            if (clean == "theresnotimetoexplain" || clean == "continue") return n;
        }
    }
    return 0;
}
void dz_finish(string goal) {
    if (get_property("auto_stayInRun").to_boolean())
        abort("[Don Zombie] Leaving you in run because auto_stayInRun is enabled.");
    if (goal == "")
        abort("[Don Zombie] Final class left to you. Use the prism in the relay browser, or don_zombie finish pm for Pastamancer.");
    if (current_round() > 0 || in_multi_fight() || fight_follows_choice() || choice_follows_fight())
        abort("[Don Zombie] Finish the current encounter in relay.");
    if (!handling_choice()) {
        if (my_path() != $path[Zombie Slayer] || in_hardcore() || get_property("kingLiberated").to_boolean() || get_property("questL13Final") != "step13")
            abort("[Don Zombie] The prism is not ready. Check questL13Final.");
        if (!dz_current() || !dz_done(dz_state()))
            abort("[Don Zombie] Pistol still unresolved. Check status before releasing the king. Use waive only if you want to skip credit.");
        visit_url("place.php?whichplace=nstower&action=ns_11_prism");
    }
    for i from 1 to 3 {
        if (!handling_choice() || last_choice() != 602) break;
        string [int] options = available_choice_options(false);
        int selected = dz_class_option(options,goal);
        if (selected <= 0) abort("[Don Zombie] Unexpected choice 602 options. Finish in relay.");
        run_choice(selected);
    }
    if (handling_choice() || my_class().to_string() != goal || !get_property("kingLiberated").to_boolean())
        abort("[Don Zombie] Could not verify liberation and class. Check relay before doing anything else.");
    print("[Don Zombie] King freed. Aftercore class = " + goal + ". Stopping here.", "green");
}
""",
'dz_diner.ash': r"""// Only hunter brains count as Diner food in Zombie Slayer. The Diner
// resolves at the start of combat, before the monster's own drops.
int dz_diner_distance(string layout, int pos) {
    string [int] pieces = split_string(layout,",");
    if (pos < 0 || count(pieces) != 8) return 0;
    for i from 0 to 7
        if (pieces[(pos+i)%8] == "trackside_diner") return i+1;
    return 0;
}
boolean dz_diner_doubled(string layout) {
    return contains_text(layout + "," + layout,"coal_hopper,trackside_diner");
}
int dz_diner_amount(string page) {
    int win = index_of(page,"<!--WINWINWIN-->");
    string t = dz_plain(win < 0 ? page : substring(page,0,win));
    int stop = index_of(t,"train moves ahead to the trackside diner");
    if (stop < 0) return 0;
    string segment = substring(t,stop,min(length(t),stop+500));
    int message = index_of(segment,"diner is serving more of that food you just found");
    int first = index_of(segment,"you acquire");
    if (message < 0 || first < message || first - message > 270 || contains_text(substring(segment,0,first),"somebody dropped some food")) return 0;
    // Only the first item after the copy message belongs to the Diner.
    matcher drop = create_matcher("^you acquire(?: an item| the following items?)?[: ]+ *(?:(2) +)?hunter brains?\\b(?: *\\((2)\\))?",substring(segment,first));
    if (!find(drop)) return 0;
    if (group(drop,1) == "2" || group(drop,2) == "2") return 2;
    // Some item rewards are printed as consecutive single-item tables.
    return find(create_matcher("^you acquire an item: +hunter brain +you acquire an item: +hunter brain\\b",substring(segment,first))) ? 2 : 1;
}
int dz_diner_total() {
    if (get_property("donZ_dinerRun") != dz_run_key()) return 0;
    return get_property("donZ_diner_hunter").to_int();
}
int dz_triples() {
    if (get_property("donZ_dinerRun") != dz_run_key()) return 0;
    return get_property("donZ_dinerTriples").to_int();
}
// A target is a routing hint only. It expires even for manual play or a
// missing receipt and never adds food to inventory or the copy counter.
int dz_hunter_left() {
    if (get_property("donZ_foodRun") != dz_run_key()) return 0;
    int pos = get_property("trainsetPosition").to_int();
    int left = get_property("donZ_foodDue").to_int() - pos;
    if (left < 1 || left > 8 || left != dz_diner_distance(get_property("trainsetConfiguration"),pos)) return 0;
    return left;
}
boolean dz_hunter_drop(int id, string page) {
    if (id < 1213 || id > 1227) return false;
    int win = index_of(page,"<!--WINWINWIN-->");
    if (win < 0) return false;
    // Don't mistake an opening-round Diner payout for the hunter's drop.
    string loot = contains_text(page,"Trackside Diner") ? substring(page,win) : page;
    return find(create_matcher("you acquire(?: an item)?[: ]+ *hunter brain\\b",dz_plain(loot)));
}
boolean dz_other_food(string page) {
    int win = index_of(page,"<!--WINWINWIN-->");
    if (win < 0) return false;
    // Restrict this to post-win items. Food stolen with Smash & Graaagh
    // during combat does not replace the Diner's last drop.
    matcher loot = create_matcher("(?i)you acquire an item:\\s*<b>([^<]+)</b>",substring(page,win));
    while (find(loot)) {
        item it = to_item(group(loot,1));
        if (it.fullness > 0 && !($items[crappy brain,decent brain,good brain,boss brain,hunter brain] contains it)) return true;
    }
    return false;
}
void dz_diner_observe(int id, string page) {
    int pos = get_property("trainsetPosition").to_int();
    string layout = get_property("trainsetConfiguration");
    if (contains_text(page,"Trackside Diner")) {
        int qty = dz_diner_amount(page);
        if (qty > 0 && (get_property("donZ_dinerRun") != dz_run_key() || pos > get_property("donZ_dinerPosition").to_int())) {
            boolean triple = qty == 2 && get_property("donZ_foodRun") == dz_run_key() &&
                get_property("donZ_foodDue").to_int() == pos;
            int total = dz_diner_total() + qty;
            int triples = dz_triples() + (triple ? 1 : 0);
            set_property("donZ_dinerRun",dz_run_key());
            set_property("donZ_dinerPosition",pos);
            set_property("donZ_diner_hunter",total);
            set_property("donZ_dinerTriples",triples);
            print("[Don Zombie] Diner +" + qty + " hunter brain" + (qty == 1 ? "" : "s") +
                (triple ? " | 3 including the original" : "") + " | copies this run " + total, "green");
        }
    }
    if (!dz_hunter_drop(id,page)) {
        if (dz_hunter_left() > 0 && dz_other_food(page)) {
            set_property("donZ_foodDue",0);
            print("[Don Zombie] Another food dropped. Resuming normal quest order.", "blue");
        }
        return;
    }
    int distance = dz_diner_distance(layout,pos);
    if (distance == 0) return;
    int due = pos + distance;
    if (get_property("donZ_foodRun") == dz_run_key() && get_property("donZ_foodDue").to_int() == due) return;
    set_property("donZ_foodRun",dz_run_key());
    set_property("donZ_foodDue",due);
    print("[Don Zombie] Hunter brain dropped | Diner in " + distance + " train advances.", "blue");
}
""",
'dz_finish.ash': r"""// At low HP Autoscend marks its last attempt, then can stop even when
// the last two ordinary swings each took off well over the remaining HP.
boolean dz_ordinary_target(monster enemy) {
    return enemy.id > 0 && !enemy.boss && dz_hunter_level(enemy.id) == 0 &&
        enemy.physical_resistance < 80 && !auto_isShadowRiftMonster(enemy);
}
int dz_swing_hp(string state, int id, int round) {
    matcher mark = create_matcher("\\(dzSwing:" + id + ":" + round + ":(\\d+)\\)",state);
    return find(mark) ? group(mark,1).to_int() : 0;
}
boolean dz_close_finish(string state, string actions, int id, int round, int hp) {
    if (round < 2 || hp <= 0 || !contains_text(state,"(last attempt)") || contains_text(state,"(dzFinish)") ||
        !ends_with(actions,"attack;attack;")) return false;
    int before = dz_swing_hp(state,id,round-2);
    int last = dz_swing_hp(state,id,round-1);
    // HP deltas include passive damage. Discount both samples by 25%.
    return hp <= 0.75 * min(before-last,last-hp);
}
""",
'dz_heartstone.ash': r"""// Only the three out-of-combat unlocks. KoLmafia names BUDS "Pals".
string dz_heart_key(effect buff) {
    switch (buff) {
        case $effect[Ultraheart]: return "Buff";
        case $effect[Best Pals]: return "Pals";
        case $effect[Lucky!]: return "Luck";
    }
    return "";
}
skill dz_heart_skill(effect buff) {
    switch (buff) {
        case $effect[Ultraheart]: return $skill[Heartstone: %buff];
        case $effect[Best Pals]: return $skill[Heartstone: %pals];
        case $effect[Lucky!]: return $skill[Heartstone: %luck];
    }
    return $skill[none];
}
int dz_heart_left(string key, boolean unlocked, string used) {
    if (!unlocked) return 0;
    if (key == "Luck") return used == "false" ? 1 : 0;
    if ((key == "Buff" || key == "Pals") && find(create_matcher("^[0-5]$",used))) return 5 - used.to_int();
    return 0;
}
int dz_heart_left(effect buff) {
    string key = dz_heart_key(buff);
    return dz_heart_left(key,get_property("heartstone"+key+"Unlocked").to_boolean(),get_property("_heartstone"+key+"Used"));
}
boolean dz_heart_due(effect buff, effect requested, int duration, int left, boolean familiarOut) {
    if (duration > 0 || left < 1 || dz_heart_key(buff) == "") return false;
    if (buff == $effect[Best Pals] && !familiarOut) return false;
    // Routine preparation never consumes the once-per-day clover replacement.
    return requested == buff || (requested == $effect[none] && buff != $effect[Lucky!]);
}
boolean dz_heart_enabled() {
    return get_property("donZ_heartstoneMode") != "off";
}
string dz_heart_pending(effect buff) {
    return "_donZ_heart" + dz_heart_key(buff) + "Pending";
}
boolean dz_heart_ready(effect buff, effect requested) {
    return dz_heart_due(buff,requested,have_effect(buff),dz_heart_left(buff),my_familiar() != $familiar[none]) &&
        get_property(dz_heart_pending(buff)) != dz_run_key() && auto_is_valid(dz_heart_skill(buff));
}
boolean dz_heart_cast(effect buff) {
    skill sk = dz_heart_skill(buff);
    int left = dz_heart_left(buff);
    if (!dz_heart_ready(buff,buff)) return false;
    // Leave a guard across a lost response. A new day or ascension clears it.
    string pending = dz_heart_pending(buff);
    set_property(pending,dz_run_key());
    if (!auto_have_skill(sk)) {
        print("[Don Zombie] " + sk + " unavailable while equipped. Check Heartstone unlocks.", "red");
        return false;
    }
    use_skill(1,sk);
    if (have_effect(buff) == 0) refresh_status();
    boolean active = have_effect(buff) > 0;
    if (active && dz_heart_left(buff) == left - 1) remove_property(pending);
    else {
        print("[Don Zombie] Could not confirm both the effect and daily count for " + sk + ". Pausing this skill for today.", "red");
        if (!active && buff == $effect[Lucky!]) abort("[Don Zombie] Check Lucky! before spending another clover source.");
    }
    return active;
}
// A single temporary accessory swap covers both routine buffs. Explicit
// provider requests and speculative checks only consider their own effect.
boolean dz_heart_use(effect requested, boolean speculative) {
    if (!dz_heart_enabled() || !dz_current() || !dz_softcore_zombie() || current_round() > 0 ||
        handling_choice() || in_multi_fight() || choice_follows_fight() || fight_follows_choice()) return false;
    boolean [effect] due;
    foreach buff in $effects[Ultraheart,Best Pals,Lucky!] {
        if (dz_heart_ready(buff,requested)) due[buff] = true;
    }
    if (count(due) == 0) return false;
    item source = dz_gem_source($item[Heartstone]);
    if (source == $item[none]) return false;
    if (speculative) return true;
    slot where = dz_buff_slot();
    item old = equipped_item(where);
    boolean swap = !have_equipped(source);
    boolean applied = false;
    try {
        if (swap && (!equip(where,source) || equipped_item(where) != source)) return false;
        foreach buff in due if (dz_heart_cast(buff)) applied = true;
    } finally {
        if (swap && equipped_item(where) != old) {
            equip(where,old);
            if (equipped_item(where) != old)
                abort("[Don Zombie] Could not restore " + old + " in " + where + " after Heartstone. Check gear in relay.");
        }
    }
    return applied;
}
void dz_heart_config(string mode) {
    if (mode == "on" || mode == "off") set_property("donZ_heartstoneMode",mode);
    item source = dz_gem_source($item[Heartstone]);
    string locationText = "no usable source";
    if (source == $item[Heartstone]) locationText = have_equipped(source) ? "worn" : "in inventory";
    else if (source == $item[The Eternity Codpiece]) locationText = "socketed in " + source;
    else if (storage_amount($item[Heartstone]) > 0) locationText = "in storage";
    string line = "Heartstone | " + (dz_heart_enabled() ? "on" : "off") + " | " + locationText;
    foreach buff in $effects[Ultraheart,Best Pals,Lucky!] {
        string key = dz_heart_key(buff);
        string state = !get_property("heartstone"+key+"Unlocked").to_boolean() ? "locked" :
            (get_property(dz_heart_pending(buff)) == dz_run_key() ? "paused" : dz_heart_left(buff) + " left");
        line += " | " + buff + " " + state + " (" + have_effect(buff) + " turns)";
    }
    print(line);
}
""",
'dz_kill.inc': r"""    boolean track = dz_current() && in_zombieSlayer() && my_hp() > 0 && my_hp() * 10 < my_maxhp() * 6 &&
        round < defaultRoundLimit() && my_location() != $location[The Slime Tube] && dz_ordinary_target(enemy);
    if (track && my_hp() * 10 < my_maxhp() * 3 &&
        dz_close_finish(get_property("_auto_combatState"),get_property("_lastCombatActions"),enemy.id,round,monster_hp()) &&
        !canSurvive(2.5)) {
        combat_status_add("dzFinish");
        print("[Don Zombie] One last attack against " + enemy + " at " + monster_hp() + " estimated HP.", "blue");
        return "attack with weapon";
    }
    retval = auto_combatDefaultStage5(round, enemy, text);
    if (track && retval == "attack with weapon" && monster_hp() > 0)
        combat_status_add("dzSwing:" + enemy.id + ":" + round + ":" + monster_hp());
""",
'dz_loop.inc': r"""    // Keep a stalled task list separate from a normal bedtime. A consumable
    // can restore playable turns even after the task loop has ended.
    int lastResume = -1;
    while (true) {
        while (doTasks()) consumeStuff();
        if (dz_stalled) return;

        int before = my_adventures();
        int day = my_daycount();
        boolean done = doBedtime();
        dz_organ_status();
        if (my_daycount() == day && my_turncount() != lastResume &&
            dz_resume_after_bed(before, my_adventures(), auto_advToReserve(), my_inebriety(),
                inebriety_limit(), get_property("_auto_doneToday").to_boolean(), almostRollover())) {
            dz_guard();
            dz_idle();
            lastResume = my_turncount();
            print("[Don Zombie] Bedtime restored playable adventures. Resuming quests.", "blue");
            continue;
        }
        dz_print_completed();
        if (done) auto_log_info("Done for today (" + my_daycount() + "), beep boop");
        return;
    }
""",
'dz_main.inc': r"""void main(string... raw) {
    string [int] args;
    if (count(raw) > 0) args = split_string(dz_trim(join_strings(raw," ")), "\\s+");
    string cmd = count(args) == 0 ? "status" : to_lower_case(args[0]);
    if (cmd == "heartstone") {
        string mode = count(args) == 2 ? to_lower_case(args[1]) : "";
        if (count(args) == 1 || mode == "on" || mode == "off") dz_heart_config(mode);
        else dz_help();
        return;
    }
    if (cmd == "petasus") {
        string mode = count(args) == 2 ? to_lower_case(args[1]) : "";
        if (count(args) == 1 || mode == "on" || mode == "off") dz_petasus_config(mode);
        else dz_help();
        return;
    }
    if (cmd == "pistol") {
        string action = count(args) == 2 ? to_lower_case(args[1]) : "";
        if (count(args) == 1 || action == "donated" || action == "off") dz_pistol_config(action);
        else dz_help();
        return;
    }
    if (cmd == "sim" && count(args) == 1) { dz_prep("items",true); return; }
    if (cmd == "prep") {
        if (count(args)==2 && to_lower_case(args[1])=="raid") { dz_boss_prep(); return; }
        string profile = "items";
        boolean preview = false;
        boolean named = false;
        foreach i,arg in args {
            if (i == 0) continue;
            string word = to_lower_case(arg);
            if (word == "sim" && !preview) preview = true;
            else if (!named && ($strings[items,pool,cold,init] contains word)) { profile = word; named = true; }
            else { dz_help(); return; }
        }
        dz_prep(profile,preview);
        return;
    }
    if (cmd == "rift") {
        if (count(args) == 1) dz_rift_status();
        else if (count(args) == 2 && to_lower_case(args[1]) == "free") dz_rift_free();
        else dz_help();
        return;
    }
    if (cmd == "bells") {
        if (count(args) == 2 && ($strings[auto,off] contains to_lower_case(args[1])))
            set_property("donZ_bellsMode",to_lower_case(args[1]));
        else if (count(args) != 1) { dz_help(); return; }
        dz_bells_status();
        return;
    }
    if (cmd == "train" && count(args) <= 2) {
        dz_train_config(count(args) == 2 ? to_lower_case(args[1]) : "");
        return;
    }
    if (cmd == "ml" && count(args) <= 2) {
        dz_bath_config(count(args) == 2 ? to_lower_case(args[1]) : "");
        return;
    }
    string goal = count(args) > 1 ? dz_class_name(to_lower_case(args[1])) : "";
    if (count(args) > 2 || (count(args) == 2 && (goal == "" || (cmd != "run" && cmd != "finish")))) {
        dz_help();
        return;
    }
    switch (cmd) {
    case "status": dz_status(); return;
    case "help": dz_help(); return;
    case "test": dz_tests(); return;
    case "check": dz_manual_check(); return;
    case "finish":
        if (goal == "") { dz_help(); return; }
        if (!dz_current() || !dz_done(dz_state())) abort("Review pistol status and run record first.");
        dz_finish(goal);
        return;
    case "retry":
        dz_idle();
        if (!dz_current() || dz_done(dz_state()) || get_property("donZ_hunter").to_int() >= 8 || my_path() != $path[Zombie Slayer])
            abort("No eligible pending attempt. A defeated deputy will not return.");
        dz_record("waiting");
        print("Re-armed. Use don_zombie run when ready.");
        return;
    case "waive":
        dz_start(true);
        print("Pistol state = " + dz_state() + ". Use don_zombie run when ready.");
        return;
    case "run":
        dz_start(false);
        if (get_property("questL13Final") == "step13") { dz_finish(goal); return; }
        if (!autoscend_migrate() && !user_confirm("Autoscend migration reported an issue. Continue?", 15000, false))
            abort("Autoscend migration needs review.");
        string old_goal = get_property("donZ_goal");
        try {
            set_property("donZ_goal",goal);
            backupSetting("printStackOnAbort",true);
            safe_preference_reset_wrapper(3);
        } finally {
            set_property("donZ_goal",old_goal);
            print("[Don Zombie] Pistol " + dz_state() + " | day " + my_daycount() + " | turns " + my_turncount() + " | pulls left " + pulls_remaining() + dz_pistol_note(), "blue");
        }
        return;
    default: dz_help(); return;
    }
}
""",
'dz_ml.ash': r"""// Called through Autoscend's ML provider, never as a general mood or MP burn.
boolean dz_bath_skip = false;
// Keep the routine XP pass from adding 30 turns of ML with no minions
// for healing. Explicit quest ML requests still use the usual checks.
boolean dz_skip_routine_bath(location place, int horde, boolean avoidCombat) {
    return horde <= 0 || place == $location[The eXtreme Slope] || avoidCombat;
}
int dz_bath_limit(string setting) {
    if (setting == "" || setting == "auto") return 3;
    if (find(create_matcher("^[0-5]$",setting))) return setting.to_int();
    return 0;
}
int dz_bath_casts() {
    string n = get_property("_bczBloodBathCasts");
    if (!find(create_matcher("^[0-9]{1,3}$",n))) return -1;
    return n.to_int();
}
// Only quote costs the route will pay. The next tier jumps to 370.
int dz_bath_cost(int used) {
    switch (used) {
        case 0: return 11;
        case 1: return 23;
        case 2: return 37;
        case 3: return 110;
        case 4: return 230;
    }
    return -1;
}
int dz_bath_bonus(int level) {
    return min(5 * level,75);
}
// Leave long XP buffs off while the Trapper can send us to the Slope.
// Step 3 means the mountain route has been cleared.
boolean dz_slope_pending(int level, int trapper) {
    return level >= 8 && trapper < 3;
}
// Autoscend requires more than five expected hits of HP to use Plague Claws.
// expected_damage already includes current ML. Estimate only the extra attack
// from a proposed increase, without relying on mitigation of that increase.
int dz_projected_hit(int hit, int attack, int moxie, int extra) {
    return max(1,hit) + (extra + 3) / 4 + max(0,attack + extra - moxie) - max(0,attack - moxie);
}
boolean dz_ml_risky(location place, int extra) {
    if (place == $location[none]) return false;
    foreach foe, rate in appearance_rates(place) {
        if (rate <= 0 || foe == $monster[none]) continue;
        int hit = dz_projected_hit(expected_damage(foe),monster_attack(foe),my_buffedstat($stat[Moxie]),extra);
        if (my_hp() <= 5 * hit) return true;
    }
    return false;
}
// Only routine leveling backs off here. Preserve dedicated quest and boss MCD settings.
boolean dz_defensive_ml(location place, boolean questML) {
    if (questML || $locations[The Boss Bat's Lair,Haert of the Cyrpt,Throne Room] contains place) return false;
    if (place == $location[The eXtreme Slope]) return true;
    if (my_mp() == 0 && my_hp() * 4 <= my_maxhp() * 3) return true;
    return dz_ml_risky(place,max(0,highest_available_mcd() - current_mcd()));
}
boolean dz_hold_bath(location place, boolean questML, boolean avoidCombat) {
    if (dz_skip_routine_bath(place,my_mp(),avoidCombat)) return true;
    if (questML) return false;
    if (have_effect($effect[Bloodbathed]) > 0) return true;
    if (dz_slope_pending(my_level(),internalQuestStatus("questL08Trapper"))) return true;
    int extra = dz_bath_bonus(my_level()) + max(0,highest_available_mcd() - current_mcd());
    return dz_ml_risky(place,extra);
}
string dz_bath_reason(int level, int used, int daily, int surplus, int duration, int ml, int ceiling, boolean avoid) {
    if (daily <= 0) return "disabled";
    if (duration > 0) return "already active";
    if (avoid) return "noncombat priority";
    int cost = dz_bath_cost(used);
    if (used < 0) return "unknown cast count";
    if (used >= daily || cost <= 0) return "daily limit";
    if (level < 10 && used >= 3) return "wait for level 10";
    if (surplus <= cost) return "protect current level";
    if (ceiling <= 0 || ml + dz_bath_bonus(level) > ceiling) return "ML limit";
    return "";
}
int dz_bath_ceiling() {
    string setting = get_property("auto_MLSafetyLimit");
    if (setting == "") return 150;
    if (!find(create_matcher("^[0-9]{1,6}$",setting))) return 0;
    return setting.to_int();
}
item dz_gem_source(item gem) {
    item cod = $item[The Eternity Codpiece];
    boolean socketed = auto_isInEternityCodpiece(gem);
    if (have_equipped(gem)) return gem;
    if (socketed && have_equipped(cod)) return cod;
    if (item_amount(gem) > 0 && auto_can_equip(gem)) return gem;
    if (socketed && item_amount(cod) > 0 && auto_can_equip(cod)) return cod;
    return $item[none];
}
item dz_bath_source() {
    return dz_gem_source($item[blood cubic zirconia]);
}
string dz_bath_block() {
    if (my_path() != $path[Zombie Slayer] || in_hardcore() || my_class() != $class[Zombie Master] ||
        !dz_current() || get_property("kingLiberated").to_boolean()) return "outside an active Don Zombie run";
    int used = dz_bath_casts();
    int spare = my_basestat($stat[submuscle]) - floor(level_to_min_substat(my_level()));
    string why = dz_bath_reason(my_level(),used,dz_bath_limit(get_property("donZ_bczMaxCasts")),
        spare,have_effect($effect[Bloodbathed]),monster_level_adjustment(),dz_bath_ceiling(),dz_bath_skip || auto_haveQueuedForcedNonCombat());
    if (why != "") return why;
    if (get_property("_donZ_bathPending") == used.to_string()) return "previous cast unconfirmed";
    if (current_round() > 0 || handling_choice() || in_multi_fight() || choice_follows_fight() || fight_follows_choice()) return "encounter open";
    if (dz_bath_source() == $item[none]) return "no usable BCZ or socketed Codpiece";
    if (!auto_wantToBCZ($skill[BCZ: Blood Bath])) return "Autoscend stat or skill restriction";
    return "";
}
slot dz_buff_slot() {
    if (equipped_item($slot[acc3]) == $item[none]) return $slot[acc3];
    if (equipped_item($slot[acc2]) == $item[none]) return $slot[acc2];
    if (equipped_item($slot[acc1]) == $item[none]) return $slot[acc1];
    return $slot[acc3];
}
boolean dz_bath_confirmed(int used, int now, int turns) {
    return used >= 0 && now == used + 1 && turns > 0;
}
boolean dz_bath_try(boolean speculative) {
    if (dz_bath_block() != "") return false;
    if (speculative) return true;
    item source = dz_bath_source();
    int used = dz_bath_casts();
    int before = monster_level_adjustment();
    slot where = dz_buff_slot();
    item old = equipped_item(where);
    boolean swap = !have_equipped(source);
    // A BCZ sitting in inventory does not grant the skill until worn.
    try {
        if (swap && (!equip(where,source) || equipped_item(where) != source)) return false;
        if (!have_skill($skill[BCZ: Blood Bath]) || dz_bath_casts() != used || dz_bath_block() != "") return false;
        // Leave a daily marker across lag or an interruption. Never repeat an uncertain spend.
        set_property("_donZ_bathPending",used);
        use_skill(1,$skill[BCZ: Blood Bath]);
    } finally {
        if (swap && equipped_item(where) != old) {
            equip(where,old);
            if (equipped_item(where) != old)
                abort("[Don Zombie] Could not restore " + old + " in " + where + " after BCZ. Check gear in relay.");
        }
    }
    // Refresh a stale modifier before Autoscend checks its other ML sources.
    if (monster_level_adjustment() < before + dz_bath_bonus(my_level()) || have_effect($effect[Bloodbathed]) == 0)
        refresh_status();
    int turns = have_effect($effect[Bloodbathed]);
    if (!dz_bath_confirmed(used,dz_bath_casts(),turns))
        abort("[Don Zombie] Blood Bath unconfirmed. Check the effect and _bczBloodBathCasts before resuming.");
    remove_property("_donZ_bathPending");
    if (monster_level_adjustment() <= before)
        abort("[Don Zombie] Bloodbathed is active but Mafia still shows no ML gain. Check status before adding more ML.");
    print("[Don Zombie] Bloodbathed for " + turns + " turns | ML " + before + " -> " + monster_level_adjustment()
        + " | cast " + (used+1) + " | cost " + dz_bath_cost(used) + " Muscle substats", "blue");
    return true;
}
void dz_bath_status() {
    int used = dz_bath_casts();
    int cost = dz_bath_cost(used);
    int daily = dz_bath_limit(get_property("donZ_bczMaxCasts"));
    string why = dz_bath_block();
    print("BCZ Blood Bath | " + (daily == 0 ? "off" : daily+" per day") + " | casts today " + (used < 0 ? "unknown" : used.to_string())
        + " | Bloodbathed " + have_effect($effect[Bloodbathed]) + " turns | current ML " + monster_level_adjustment()
        + " | bonus +" + dz_bath_bonus(my_level()) + " ML | ceiling " + dz_bath_ceiling());
    print("BCZ source " + dz_bath_source() + " | next cost " + (cost > 0 ? cost+" Muscle substats" : "outside supported range")
        + " | " + (why == "" ? "available for explicit quest ML" : why));
    if (dz_softcore_zombie() && dz_slope_pending(my_level(),internalQuestStatus("questL08Trapper")))
        print("Routine Blood Bath on hold until you clear the mountain. Existing turns run out naturally.");
}
void dz_bath_config(string setting) {
    if (setting != "" && my_id().to_int() <= 0) {
        print("Log in before changing the character's Blood Bath limit.", "red");
        return;
    }
    if (setting == "off") setting = "0";
    if (setting == "auto") remove_property("donZ_bczMaxCasts");
    else if (find(create_matcher("^[0-5]$",setting))) set_property("donZ_bczMaxCasts",setting);
    else if (setting != "") { print("Use don_zombie ml [auto|off|0-5]. Settings unchanged.", "red"); return; }
    dz_bath_status();
}
""",
'dz_opener.inc': r"""    // Up to three reusable speed items. Keep at least ten pulls for path and quest needs.
    if (day == 1 && my_turncount() < 60 && get_property("donZ_opened") != dz_run_key()) {
        set_property("donZ_opened", dz_run_key());
        int used = 0;
        foreach i,it in dz_openers() {
            if (used >= 3 || pulls_remaining() <= 10) break;
            if (!dz_has_pull(it) || !auto_is_valid(it)) continue;
            if (it == $item[Buddy Bjorn] && !pathHasFamiliar()) continue;
            if (pullXWhenHaveY(it,1,0) && item_amount(it) > 0) used += 1;
        }
        print("[Don Zombie] Opening gear pulls = " + used + ". Remaining pulls = " + pulls_remaining(), "blue");
    }
""",
'dz_outfit.inc': r"""    string route = dz_slope_plan(dz_slope_list(),auto_haveMcHugeLargeSkis(),
        possessOutfit("eXtreme Cold-Weather Gear",true),isAboutToPowerlevel());
    if (route == "defer") {
        auto_log_debug("Saving the Slope for later. The supply list blocks the McHugeLarge left pole.");
        return false;
    }
    if (route == "skis") {
        if (!auto_equipAllMcHugeLarge() || !dz_wearing_skis())
            abort("[Don Zombie] Could not equip all five McHugeLarge pieces. Check the ski gear in relay.");
    } else if (route == "winter") {
        if (!autoOutfit("eXtreme Cold-Weather Gear"))
            abort("[Don Zombie] Could not queue the eXtreme Cold-Weather Gear. Check equipment overrides.");
    } else if (possessOutfit("eXtreme Cold-Weather Gear")) {
        auto_log_warning("Cannot wear the eXtreme Cold-Weather Gear yet.");
        return false;
    }

""",
'dz_palindome.ash': r"""// The normal Palindome task still collects photographs and Volume I.
// Once the shelves are ready, route from the quest log and real ingredients.
boolean dz_photos_ready() {
    if (!hasILoveMeVolI()) return false;
    foreach id in $ints[2259,7264,7263,7265] if (item_amount(to_item(id)) < 1) return false;
    return true;
}
boolean dz_have_gem() {
    return item_amount($item[Mega Gem]) + equipped_amount($item[Mega Gem]) > 0;
}
string dz_stew_stock() {
    string line = "[Don Zombie] Mega Gem | " + get_property("questL11Palindome");
    foreach it in $items[bird rib,lion oil,wet stew,stunt nuts,wet stunt nut stew,Mega Gem]
        line += " | " + it + " " + (item_amount(it) + equipped_amount(it));
    return line;
}
void dz_stew_stop(string reason) {
    print(dz_stew_stock(),"red");
    abort("[Don Zombie] " + reason + " Check the Palindome and inventory before resuming.");
}
// A finished bowl is a quest item. Never try to pull it or farm it as a drop.
string dz_stew_plan(boolean [item] have, boolean [item] pull, int left) {
    if (have[$item[Mega Gem]]) return "boss";
    if (have[$item[wet stunt nut stew]]) return "deliver";
    if (have[$item[wet stew]] && have[$item[stunt nuts]]) return "finish stew";
    if (!have[$item[wet stew]]) {
        if (have[$item[bird rib]] && have[$item[lion oil]]) return "cook base";
        if (left > 0 && pull[$item[wet stew]]) return "pull base";
        // A single remaining pull can avoid the whole Palindome detour for nuts.
        if (left == 1 && !have[$item[stunt nuts]] && pull[$item[stunt nuts]] &&
            !have[$item[bird rib]] && !have[$item[lion oil]]) return "pull nuts";
        if (left > 0 && !have[$item[bird rib]] && pull[$item[bird rib]]) return "pull rib";
        if (left > 0 && !have[$item[lion oil]] && pull[$item[lion oil]]) return "pull oil";
        return "grove";
    }
    if (left > 0 && pull[$item[stunt nuts]]) return "pull nuts";
    return "nuts";
}
boolean [item] dz_stew_attempted;
string dz_stew_next() {
    boolean [item] have;
    boolean [item] pull;
    int left = can_interact() ? 0 : pulls_remaining();
    foreach it in $items[wet stew,stunt nuts,bird rib,lion oil,wet stunt nut stew,Mega Gem] {
        have[it] = item_amount(it) > 0;
        if (left > 0 && !have[it] && !dz_stew_attempted[it] && it.tradeable && storage_amount(it) > 0)
            pull[it] = canPull(it) && auto_is_valid(it);
    }
    have[$item[Mega Gem]] = dz_have_gem();
    return dz_stew_plan(have,pull,left);
}
boolean dz_stew_cook(item a, item b, item product) {
    if (item_amount(a) < 1 || item_amount(b) < 1 || item_amount(product) > 0)
        dz_stew_stop("Unexpected ingredients for " + product + ".");
    print("[Don Zombie] Cooking " + a + " + " + b + " for " + product + ".", "blue");
    autoCraft("cook",1,a,b);
    if (item_amount(product) < 1) dz_stew_stop("Could not confirm cooking " + product + ".");
    return true;
}
boolean dz_stew_pull(item it) {
    dz_stew_attempted[it] = true;
    pullXWhenHaveY(it,1,0);
    if (item_amount(it) > 0) return true;
    print("[Don Zombie] Could not pull " + it + ". Rechecking the recipe.", "blue");
    return false;
}
// Choose the other monster when this fight can already supply one ingredient.
// Never spend Club Across on a wanderer, or on a fight for the last needed drop.
monster dz_grove_victim(monster enemy, boolean rib, boolean oil) {
    if (!($monsters[white lion,whitesnake,white chocolate golem,Knight in White Satin] contains enemy))
        return $monster[none];
    if (!rib && enemy != $monster[whitesnake]) return $monster[whitesnake];
    if (!oil && enemy != $monster[white lion]) return $monster[white lion];
    return $monster[none];
}
boolean dz_grove_club = false;
int dz_ingredient_tries = 0;
string dz_ingredient_goal = "";
boolean dz_stew_farm(boolean grove) {
    location place = grove ? $location[Whitey's Grove] : $location[Inside the Palindome];
    phylum kind = grove ? $phylum[beast] : $phylum[dude];
    if (get_property("screechCombats").to_int() > 0 && is_banished(kind)) {
        set_property("screechDelay",kind);
        return false;
    }
    string goal = "stunt nuts";
    if (grove) goal = item_amount($item[bird rib]) > 0 ? "lion oil" :
        item_amount($item[lion oil]) > 0 ? "bird rib" : "bird rib and lion oil";
    if (dz_ingredient_goal != goal) {
        dz_ingredient_goal = goal;
        dz_ingredient_tries = 0;
    }
    if (dz_ingredient_tries >= 8) dz_stew_stop("Eight attempts without " + goal + " at " + place + ".");
    print("[Don Zombie] Looking for " + goal + " at " + place + " (" + (dz_ingredient_tries+1) + "/8).", "blue");
    equipBaseline();
    if (!grove && !autoEquip($slot[acc3],$item[486])) dz_stew_stop("Could not request the Talisman.");
    item club = $item[legendary seal-clubbing club];
    boolean useClub = grove && (item_amount(club) > 0 || have_equipped(club)) &&
        auto_clubEmAcrossTheBattlefieldsRemaining() > 0 && autoEquip($slot[weapon],club);
    addToMaximize("5item");
    providePlusCombat(15,place,false);
    dz_guard();
    dz_idle();
    if (!auto_unreservedAdvRemaining() || almostRollover()) return false;
    string old = get_property("choiceAdventure1589");
    boolean acted;
    try {
        dz_grove_club = useClub;
        dz_ingredient_tries++;
        acted = autoAdv(1,place);
    } finally {
        dz_grove_club = false;
        if (get_property("choiceAdventure1589") != old) set_property("choiceAdventure1589",old);
    }
    dz_idle();
    if (!acted) dz_stew_stop("Could not adventure at " + place + " for " + goal + ".");
    return true;
}
void dz_wear_talisman() {
    if (!have_equipped($item[486]) && (!equip($slot[acc3],$item[486]) || !have_equipped($item[486])))
        dz_stew_stop("Could not equip the Talisman.");
}
boolean dz_pal_photos() {
    useILoveMeVolI();
    dz_wear_talisman();
    visit_url("place.php?whichplace=palindome&action=pal_drlabel");
    if (!handling_choice() || last_choice() != 872) dz_stew_stop("Expected Dr. Awkward's photo shelves.");
    run_choice(1,"photo1=2259&photo2=7264&photo3=7263&photo4=7265");
    dz_idle();
    if (internalQuestStatus("questL11Palindome") < 1) dz_stew_stop("Could not confirm the photographs.");
    return true;
}
boolean dz_meet_alarm(int stage) {
    if (stage == 1) {
        if (item_amount($item[7270]) == 0 || !use(1,$item[7270])) dz_stew_stop("Could not read Volume II.");
        set_property("_auto_forcePokefamRestore",true);
        acquireHP();
    }
    dz_wear_talisman();
    dz_idle();
    visit_url("place.php?whichplace=palindome&action=pal_mrlabel");
    dz_idle();
    if (dz_have_gem()) {
        print("[Don Zombie] Mr. Alarm gave us the Mega Gem. Ready for Dr. Awkward.", "green");
        return true;
    }
    if (stage < 3 && internalQuestStatus("questL11Palindome") >= 3) return true;
    dz_stew_stop(stage < 3 ? "Mr. Alarm did not request the stew." : "Mr. Alarm did not give us the Mega Gem.");
    return false;
}
// Dispatch the boss without re-entering Autoscend's ingredient and photo loops.
// The bypass helper checks the actual gear again after dz_pre has maximized.
boolean dz_pal_boss() {
    if (!autoEquip($slot[acc2],$item[Mega Gem]) || !autoEquip($slot[acc3],$item[486]))
        dz_stew_stop("Could not request both accessories for Dr. Awkward.");
    string [int] pages;
    int option = random(3) + 1;
    pages[0] = "place.php?whichplace=palindome&action=pal_drlabel";
    pages[1] = "choice.php?pwd&whichchoice=131&option=" + option;
    string prior = get_property("choiceAdventure131");
    try {
        set_property("choiceAdventure131",option);
        set_property("auto_nextEncounter","Dr. Awkward");
        autoAdvBypass(0,pages,$location[Noob Cave],"");
    } finally {
        set_property("choiceAdventure131",prior);
        set_property("auto_nextEncounter","");
    }
    dz_idle();
    if (internalQuestStatus("questL11Palindome") <= 5 && item_amount($item[2268]) < 1)
        dz_stew_stop("Could not confirm Dr. Awkward's defeat.");
    return true;
}
boolean dz_palindome() {
    int stage = internalQuestStatus("questL11Palindome");
    if (stage < 0 || stage > 5 || !possessEquipment($item[486])) return false;
    if (!auto_unreservedAdvRemaining() || get_property("_auto_doneToday").to_boolean() ||
        my_inebriety() > inebriety_limit() || almostRollover()) return false;
    dz_guard();
    dz_idle();
    if (stage == 0) return dz_photos_ready() ? dz_pal_photos() : L11_palindome();
    if (stage < 3 && !dz_have_gem()) return dz_meet_alarm(stage);
    // Never farm another bowl against a stale delivery or boss flag.
    if (!dz_have_gem() && (stage == 5 || (stage == 4 && item_amount($item[wet stunt nut stew]) == 0))) {
        cli_execute("refresh inventory");
        if (stage == 5 && !dz_have_gem()) dz_stew_stop("The quest requires the Mega Gem but it is missing.");
        if (!dz_have_gem() && item_amount($item[wet stunt nut stew]) == 0)
            dz_stew_stop("The quest says to deliver the stew but it is missing.");
    }
    // Re-evaluate after each action. A failed storage request is excluded for this run.
    while (true) {
        string plan = dz_stew_next();
        switch (plan) {
            case "boss": return dz_pal_boss();
            case "deliver": return dz_meet_alarm(stage);
            case "cook base": return dz_stew_cook($item[bird rib],$item[lion oil],$item[wet stew]);
            case "finish stew": return dz_stew_cook($item[wet stew],$item[stunt nuts],$item[wet stunt nut stew]);
            case "pull base": if (dz_stew_pull($item[wet stew])) return true; break;
            case "pull nuts": if (dz_stew_pull($item[stunt nuts])) return true; break;
            case "pull rib": if (dz_stew_pull($item[bird rib])) return true; break;
            case "pull oil": if (dz_stew_pull($item[lion oil])) return true; break;
            case "grove": return dz_stew_farm(true);
            case "nuts": return dz_stew_farm(false);
            default: dz_stew_stop("Unexpected recipe state."); return false;
        }
    }
    return false;
}
""",
'dz_petasus.ash': r"""// Use the wearable item by ID so the script still parses with older item data.
item dz_petasus() {
    item hat = to_item(12531);
    return hat.to_slot() == $slot[hat] ? hat : $item[none];
}
boolean dz_petasus_on() {
    return get_property("donZ_petasusMode") != "off";
}
boolean dz_petasus_ready(item hat) {
    return hat != $item[none] && (equipped_item($slot[hat]) == hat || item_amount(hat) > 0) &&
        auto_can_equip(hat);
}
// The Maximizer can prune a lower-scoring hat before testing a minimum.
// Leave those searches, resistance checks and required gear alone.
string dz_petasus_goal(string req) {
    string lower = to_lower_case(req);
    if (contains_text(lower,"petasus") || contains_text(lower,"12531")) return req;
    if (find(create_matcher("(?:^|[^a-z])min(?:imum)?\\b",lower)) ||
        dz_has_goal(req,"(?:hot|cold|spooky|stench|sleaze) res(?:istance)?")) return req;
    foreach i,part in split_string(lower,",") {
        string term = dz_trim(part);
        if (term == "-hat" || starts_with(term,"+outfit ") || starts_with(term,"outfit ")) return req;
        matcher required = create_matcher("^\\+?equip\\s+(.+)$",term);
        if (find(required) && to_item(group(required,1)).to_slot() == $slot[hat]) return req;
    }
    return req + (req == "" || ends_with(req,",") ? "" : ",") + "+750bonus pegasus petasus";
}
string dz_prefer_petasus(string req) {
    if (!dz_petasus_on() || !dz_current() || !dz_softcore_zombie() ||
        get_property("auto_equipment_override_hat") != "" || get_property("_auto_maximize_equip_hat") != "" ||
        !dz_petasus_ready(dz_petasus())) return req;
    return dz_petasus_goal(req);
}
void dz_petasus_config(string mode) {
    if (mode == "on" || mode == "off") set_property("donZ_petasusMode",mode);
    item hat = dz_petasus();
    string state = "not on hand";
    if (hat == $item[none]) state = "update KoLmafia for hat support";
    else if (equipped_item($slot[hat]) == hat) state = "worn";
    else if (item_amount(hat) > 0) state = dz_petasus_ready(hat) ? "in inventory" : "cannot equip yet";
    else if (storage_amount(hat) > 0) state = "in storage";
    else if (item_amount(to_item(12530)) > 0) state = "still packaged";
    string overrideHat = get_property("auto_equipment_override_hat");
    print("Pegasus petasus | preference " + (dz_petasus_on() ? "on" : "off") + " | " + state +
        (overrideHat == "" ? "" : " | hat override " + overrideHat));
}
""",
'dz_prep.ash': r"""// Inspect Mafia's five real socket slots and verify the same state in choice
// 1588. Never ask retrieve_item or the maximizer to obtain a gem.
boolean dz_cod_page(string page) {
    boolean [int] seen;
    matcher fields = create_matcher('name="which" value="([1-5])" /><select name="iid"[^>]*>(.*?)</select>',page);
    while (find(fields)) {
        int i = to_int(group(fields,1));
        if (seen[i]) return false;
        seen[i] = true;
        matcher selected = create_matcher('<option selected[^>]*value="([0-9]+)"',group(fields,2));
        item actual = $item[none];
        if (find(selected)) {
            int id = to_int(group(selected,1));
            actual = to_item(id);
            if (id != 0 && actual == $item[none]) return false;
            if (find(selected)) return false;
        } else if (contains_text(group(fields,2), " selected")) return false;
        if (actual != equipped_item(dz_socket(i))) return false;
    }
    return count(seen) == 5;
}
boolean dz_can_prep() {
    return my_id().to_int() > 0 && get_property("kingLiberated").to_boolean() && can_interact() &&
        current_round()==0 && !in_multi_fight() && !choice_follows_fight() && !fight_follows_choice();
}
boolean dz_in_decorator() {
    return dz_can_prep() && dz_cod_available() && handling_choice() && last_choice()==1588;
}
boolean dz_socket_change(int i, item oldGem, item newGem) {
    // Mafia can leave this walk-away choice during its inventory refresh.
    // Reopen and recheck the live form before sending another edit.
    if (!handling_choice() && dz_can_prep() && dz_cod_available()) {
        string live = visit_url("inventory.php?action=docodpiece");
        if (!dz_cod_page(live)) return false;
    }
    if (!dz_in_decorator() || i < 1 || i > 5 || equipped_item(dz_socket(i)) != oldGem) return false;
    boolean removing = newGem == $item[none];
    if (dz_separate(newGem)) return false;
    if (removing && oldGem == $item[none]) return false;
    if (!removing && oldGem != $item[none]) return false;
    item tracked = removing ? oldGem : newGem;
    int before = item_amount(tracked);
    if (!removing && before < 1) return false;
    string action = removing ? "2&which="+i : "1&which="+i+"&iid="+newGem.to_int();
    string page = visit_url("choice.php?whichchoice=1588&option="+action+"&pwd",true,true);
    return dz_can_prep() && (!handling_choice() || last_choice()==1588) &&
        dz_cod_page(page) && equipped_item(dz_socket(i)) == newGem &&
        item_amount(tracked) == before + (removing ? 1 : -1);
}
void dz_check_plan(item [int] plan) {
    foreach i,it in plan {
        if (it == $item[none]) continue;
        if (dz_separate(it) || dz_copies(plan,it) > item_amount(it)+dz_copies(dz_mounted(),it))
            abort("[Don Zombie] Missing stock for " + it + ". Reload inventory and run prep sim.");
    }
}
void dz_apply_cod(item [int] plan) {
    dz_check_plan(plan);
    foreach i,it in plan {
        item old = equipped_item(dz_socket(i));
        if (old == it) continue;
        if (it != $item[none] && item_amount(it) < 1)
            abort("[Don Zombie] Stock changed. Check slot " + i + " and rerun prep sim.");
        if (old != $item[none] && !dz_socket_change(i,old,$item[none]))
            abort("[Don Zombie] Unverified removal from slot " + i + ". Inspect the Codpiece before resuming.");
        if (it != $item[none] && !dz_socket_change(i,$item[none],it))
            abort("[Don Zombie] Unverified insertion in slot " + i + ". Check inventory and the Codpiece before resuming.");
    }
    foreach i,it in plan if (equipped_item(dz_socket(i)) != it) abort("[Don Zombie] Final Codpiece check failed.");
}
int dz_on_hand(item it) {
    return item_amount(it) + equipped_amount(it) + storage_amount(it);
}
void dz_preflight() {
    print("Softcore Zombie Slayer | pre-ascension checks", "blue");
    int clan = get_clan_id();
    boolean key = item_amount($item[Clan VIP Lounge key]) > 0;
    print("Sheriff | " + (clan > 0 ? get_clan_name()+" (#"+clan+")" : "no clan") +
        " | VIP key " + (key ? "yes" : "missing") + " | prop picks used today " + get_property("_photoBoothEquipment").to_int()+"/3");
    if (clan > 0 && key) print("Photo booth | " + ((get_clan_lounge() contains $item[photo booth sized crate]) ? "installed" : "not detected"));
    dz_heart_config("");
    dz_petasus_config("");
    dz_bells_status();
    print("Workshed | " + get_workshed() + " | train mode " + dz_train_mode() + " | Blood Bath cap " + dz_bath_limit(get_property("donZ_bczMaxCasts")) + "/day");
    foreach gem in $items[blood cubic zirconia,Peridot of Peril,Heartstone] {
        boolean mounted = auto_isInEternityCodpiece(gem);
        print("Automatic pull | " + gem + " | " + (mounted ? "socketed, scheduled for removal" : (dz_on_hand(gem)>0 ? "owned" : "not detected")));
    }
    int candidates = 0;
    foreach i,it in dz_openers() {
        if (dz_on_hand(it) < 1 || candidates >= 3) continue;
        candidates++;
        print("Projected opener " + candidates + " | " + it);
    }
    print("Opening pull candidates " + candidates + "/3 | separate bridge box " + dz_on_hand($item[smut orc keepsake box]) +
        " | final eligibility checked after ascension");
    if (get_auto_attack() != 0) print("Before running use autoattack 0.", "red");
    if (get_property("auto_turbo").to_boolean()) print("Before running use set auto_turbo = false.", "red");
}
void dz_cod_sim(item [int] plan, boolean preview) {
    if (!dz_cod_available()) return;
    print((preview ? "Planned" : "Verified") + " Codpiece | " + dz_cod_stats(plan), "blue");
    if (!can_equip($item[The Eternity Codpiece])) {
        print("Equipment simulation skipped. The Codpiece must be available and wearable.", "red");
        return;
    }
    // Scope 0 with the string filter is SPECULATE_INVENTORY. Only consider
    // accessories. Never run the returned commands or apply suggestions.
    string expr = "item, +acc1, +acc2, +acc3, +equip The Eternity Codpiece, -tie";
    boolean seen = have_equipped($item[The Eternity Codpiece]);
    foreach i,rec in maximize(expr,0,0,0,"equip") if (rec.item == $item[The Eternity Codpiece]) seen = true;
    if (!seen) {
        print("Mafia could not verify the Codpiece in its accessory simulation. Check the current gear restrictions.", "red");
        return;
    }
    print("Accessory sim with current sockets | Item Drop " + simValue("Item Drop") + "% | Initiative " +
        simValue("Initiative") + "% | Cold Resistance " + simValue("Cold Resistance") + " | Pool Skill " + simValue("Pool Skill"));
    print("Current character and effects only. The projected socket bonuses above are independent of aftercore gear.");
}
void dz_prep(string profile, boolean preview) {
    if (my_id().to_int() <= 0) { print("Log in before preparing a run.", "red"); return; }
    dz_idle();
    if (!preview && !dz_can_prep()) abort("[Don Zombie] Codpiece changes require aftercore with the king freed. Use don_zombie prep sim to inspect.");
    boolean apply = !preview && dz_cod_available();
    item [int] plan;
    try {
        if (apply) {
            string page = visit_url("inventory.php?action=docodpiece");
            if (!dz_in_decorator() || !dz_cod_page(page)) abort("[Don Zombie] Could not verify all five sockets in choice 1588. No changes requested.");
        }
        item [int] current = dz_mounted();
        plan = dz_plan_cod(profile,current,get_inventory());
        print("Codpiece | " + profile + (apply ? " | loading" : " | preview"),"blue");
        for i from 1 to 5 print("  " + i + "  " + current[i] + (current[i]==plan[i] ? " (keep)" : " -> "+plan[i]));
        int shortItems = max(0,(profile=="items" ? 5 : 3) - dz_copies(plan,$item[massive gemstone]));
        int shortMix = profile=="items" ? 0 : max(0,2 - dz_copies(plan,dz_mix(profile)));
        if (shortItems > 0 || shortMix > 0) {
            if (shortItems > 0) print("Short by " + shortItems + " x massive gemstone.", "red");
            if (shortMix > 0) print("Short by " + shortMix + " x " + dz_mix(profile) + ".", "red");
            print("Using available substitutes or keeping spare gems. Check the five slots above.", "red");
        }
        if (apply) dz_apply_cod(plan);
    } finally {
        if (apply && handling_choice() && last_choice()==1588) visit_url("main.php");
    }
    dz_idle();
    if (!dz_cod_available()) print("No Eternity Codpiece available. Nothing was loaded.", "red");
    dz_preflight();
    dz_cod_sim(plan,!apply);
    print("No ascension started. Ascend manually when ready, then run don_zombie status.");
}
""",
'dz_progress.ash': r"""// The main quest stays at step2 from the diary through the Council hand-in.
// Use the individual branches and the non-Ed quest items for diagnostics.
string [string] dz_council_names() {
    string [string] names;
    names["L02Larva"] = "Mosquito larva";
    names["L03Rat"] = "Tavern";
    names["L04Bat"] = "Boss Bat";
    names["L05Goblin"] = "Goblin King";
    names["L06Friar"] = "Friars";
    names["L07Cyrptic"] = "Cyrpt";
    names["L08Trapper"] = "Trapper";
    names["L09Topping"] = "Highlands";
    names["L10Garbage"] = "Giant Trash";
    names["L11MacGuffin"] = "MacGuffin";
    names["L12War"] = "Island war";
    return names;
}
string dz_completed_council(string [string] stages) {
    string finished = "";
    foreach key,name in dz_council_names() {
        if (stages[key] == "finished") finished += (finished == "" ? "" : ", ") + name;
    }
    return finished == "" ? "none yet" : finished;
}
void dz_print_completed() {
    if (my_path() != $path[Zombie Slayer]) return;
    string [string] stages;
    foreach key in dz_council_names() stages[key] = get_property("quest" + key);
    print("[Don Zombie] Council quests finished through L12 | " + dz_completed_council(stages));
}
string dz_open_council() {
    string open = "";
    foreach q in dz_council_names() {
        string stage = get_property("quest" + q);
        if (stage != "finished") open += (open == "" ? "" : ", ") + q + " " + stage;
    }
    return open;
}
string dz_branches() {
    string branches = "";
    foreach q in $strings[Black,Shen,Ron,Palindome,Manor,Worship,Desert,Pyramid] {
        branches += (branches == "" ? "" : " | ") + q + " " + get_property("questL11" + q);
        if (q == "Desert") branches += " " + get_property("desertExploration").to_int() + "%";
    }
    return branches;
}
string dz_staff_stock() {
    string stock = "";
    foreach id in $ints[2180,2268,2286,2323,2324,2325,2334] {
        item part = to_item(id);
        stock += (stock == "" ? "" : " | ") + part + " " + item_amount(part);
        if (equipped_amount(part) > 0) stock += " (equipped)";
    }
    return stock;
}
// Autoscend only reads the diary at step1. When a run is resumed at step2,
// stale Copperhead flags can rule out both the Talisman and the Palindome.
boolean dz_diary_stage(string mac, string pal, string pyramid, string shen, string ron) {
    return mac == "step2" && (pal == "started" || pal == "unstarted") && pyramid == "unstarted" &&
        (shen == "unstarted" || ron == "unstarted");
}
boolean dz_diary_gap() {
    if (!dz_diary_stage(get_property("questL11MacGuffin"), get_property("questL11Palindome"),
        get_property("questL11Pyramid"), get_property("questL11Shen"), get_property("questL11Ron"))) return false;
    // The assembled Talisman or any later Staff of Fats form supersedes these flags.
    foreach id in $ints[486,2268,2324,2325,2334] {
        item it = to_item(id);
        if (item_amount(it) + equipped_amount(it,true) + closet_amount(it) > 0) return false;
    }
    return true;
}
boolean dz_charm_conflict(string shen, string ron, boolean charm, boolean rampant) {
    return (charm && shen != "finished") || (rampant && ron != "finished");
}
boolean dz_diary_checked = false;
void dz_check_diary() {
    if (dz_diary_checked || !dz_diary_gap() || !auto_unreservedAdvRemaining() ||
        get_property("_auto_doneToday").to_boolean() || my_inebriety() > inebriety_limit() || almostRollover()) return;
    dz_guard();
    dz_idle();
    dz_diary_checked = true;
    // Recover any later steps from the quest log before asking Mafia to parse
    // the reusable diary. Never write quest preferences or count a read as a turn.
    print("[Don Zombie] Checking missing Copperhead quests against the quest log.", "blue");
    if (!cli_execute("refresh quests") || !dz_diary_gap()) return;
    dz_guard();
    dz_idle();
    if (dz_charm_conflict(get_property("questL11Shen"), get_property("questL11Ron"),
        item_amount($item[7178]) + closet_amount($item[7178]) > 0,
        item_amount($item[7186]) + closet_amount($item[7186]) > 0)) {
        print("[Don Zombie] A Copperhead Charm disagrees with the quest log. Check the Talisman before repeating either branch.", "red");
        return;
    }
    if (item_amount($item[2044]) < 1) {
        print("[Don Zombie] Missing your father's MacGuffin diary in inventory.", "red");
        return;
    }
    use(1,$item[2044]);
    print("[Don Zombie] Reread MacGuffin diary | Shen " + get_property("questL11Shen") +
        " | Ron " + get_property("questL11Ron"), dz_diary_gap() ? "red" : "blue");
}

void dz_quest_status() {
    if (my_path() != $path[Zombie Slayer]) return;
    dz_print_completed();
    string open = dz_open_council();
    print("[Don Zombie] Council through L12 | " + (open == "" ? "complete" : open) +
        " | Tower " + get_property("questL13Final") + " | auto_stayInRun " + get_property("auto_stayInRun").to_boolean());
    if (get_property("questL11MacGuffin") != "step2") return;
    print("[Don Zombie] MacGuffin | " + dz_branches());
    print("[Don Zombie] Quest items | " + dz_staff_stock());
    if (get_property("questL11Palindome") != "finished") {
        print("[Don Zombie] Diary " + item_amount($item[2044]) + " | Shen charm " + item_amount($item[7178]) +
            " | Ron charm " + item_amount($item[7186]) + " | Talisman " +
            (item_amount($item[486]) + equipped_amount($item[486],true)) + " | in closet " + closet_amount($item[486]));
        if (internalQuestStatus("questL11Palindome") >= 1) print(dz_stew_stock());
        if (dz_diary_gap()) print(dz_diary_checked ?
            "[Don Zombie] Copperhead progress still missing. Check the diary and quest log in relay before resuming." :
            "[Don Zombie] Missing Copperhead progress. Run will check the quest log and reread the diary if needed.", "blue");
    }
    if (get_property("questL11Pyramid") == "step3")
        print("[Don Zombie] Pyramid position " + get_property("pyramidPosition") +
            " | bomb used " + get_property("pyramidBombUsed"));
}

// Keep the normal bedtime exits for reserved turns, rollover and a completed day.
// A declined task list with playable turns should never trigger mail processing.
boolean dz_stalled = false;
boolean dz_no_task() {
    if (!auto_unreservedAdvRemaining() || get_property("_auto_doneToday").to_boolean() ||
        my_inebriety() > inebriety_limit() || almostRollover()) return false;
    dz_guard();
    dz_idle();
    dz_stalled = true;
    print("[Don Zombie] No eligible task with " + my_adventures() + " adventures left. Skipping bedtime and mail cleanup.", "red");
    dz_quest_status();
    dz_war_status();
    return false;
}

// A nightcap can add turns that cannot be played today. Only restart the
// quest loop after a real gain, and only once at the same turn number.
boolean dz_resume_after_bed(int before, int after, int reserve, int drunk, int limit,
                            boolean stopping, boolean nearRoll) {
    return !stopping && !nearRoll && after > before && after > reserve && drunk <= limit;
}
""",
'dz_rift.ash': r"""// Leave the phone, choices and lodestone to the player. Only the separate
// "rift free" command can request a Rift, through an already selected entrance.
boolean dz_is_rift(location loc) {
    return loc == $location[Shadow Rift] || loc.zone == "Shadow Rift";
}
location dz_rift_entrance(string ingress) {
    switch (ingress) {
    case "desertbeach": return $location[Shadow Rift (Desert Beach)];
    case "forestvillage": return $location[Shadow Rift (Forest Village)];
    case "mclargehuge": return $location[Shadow Rift (Mt. McLargeHuge)];
    case "beanstalk": return $location[Shadow Rift (Somewhere Over the Beanstalk)];
    case "manor3": return $location[Shadow Rift (Spookyraven Manor Third Floor)];
    case "8bit": return $location[Shadow Rift (The 8-Bit Realm)];
    case "pyramid": return $location[Shadow Rift (The Ancient Buried Pyramid)];
    case "giantcastle": return $location[Shadow Rift (The Castle in the Clouds in the Sky)];
    case "woods": return $location[Shadow Rift (The Distant Woods)];
    case "hiddencity": return $location[Shadow Rift (The Hidden City)];
    case "cemetery": return $location[Shadow Rift (The Misspelled Cemetary)];
    case "plains": return $location[Shadow Rift (The Nearby Plains)];
    case "town_right": return $location[Shadow Rift (The Right Side of the Tracks)];
    }
    return $location[none];
}
boolean dz_rift_target(location loc, string kind, string target) {
    if (!dz_is_rift(loc) || loc == $location[Shadow Rift] || target == "") return false;
    if (kind == "artifact")
        return $strings[shadow lighter,shadow heptahedron,shadow bucket,shadow heart,shadow snowflake,shadow wave] contains target;
    if (kind != "items") return false;
    foreach m in get_location_monsters(loc)
        foreach drop in item_drops(m)
            if (to_string(drop) == target) return true;
    return false;
}
string dz_rift_reason(string quest, int affinity, int remaining, boolean stone, location loc, string kind, string target) {
    if (quest != "started") return "No active unfinished Rufus quest.";
    if (affinity <= 0) return "Shadow Affinity is gone. No paid fights.";
    if (stone) return "Use or keep your lodestone manually.";
    if (remaining <= 0 || remaining > 11) return "Check the next Rift choice in relay.";
    if (loc == $location[none]) return "Choose your entrance manually first.";
    if (kind == "entity") return "Handle entity quests manually.";
    if (!dz_rift_target(loc,kind,target)) return "Unverified target or wrong entrance for this quest.";
    return "";
}
string dz_rift_reason() {
    return dz_rift_reason(get_property("questRufus"),have_effect($effect[Shadow Affinity]),
        get_property("encountersUntilSRChoice").to_int(),item_amount($item[Rufus\'s shadow lodestone]) > 0,
        dz_rift_entrance(get_property("shadowRiftIngress")),get_property("rufusQuestType"),get_property("rufusQuestTarget"));
}
void dz_rift_status() {
    string quest = get_property("questRufus");
    if (quest == "") quest = "unknown";
    if (quest == "started" || quest == "step1") quest += " " + get_property("rufusQuestType") + " " + get_property("rufusQuestTarget");
    print("[Don Zombie] Normal runs skip Rifts | Rufus " + quest + " | entrance " +
        dz_rift_entrance(get_property("shadowRiftIngress")) + " | Shadow Affinity " + have_effect($effect[Shadow Affinity]) +
        " | fights today " + get_property("_shadowRiftCombats").to_int() + " | until choice " + get_property("encountersUntilSRChoice").to_int());
}
// Ignore all physical damage. Leave headroom for scaling, misses and rounding.
boolean dz_rift_can_hit(int hit, int defense, int dmg, int hp, int rounds) {
    return rounds > 0 && hp > 0 && defense > 0 && hit >= defense+25 && dmg > 0 && dmg*rounds >= hp;
}
int dz_rift_damage(monster m) {
    int resist = max(m.elemental_resistance,get_property("_shadowRiftCombats").to_int()) + 5;
    int total = 0;
    foreach el in $elements[hot,cold,spooky,stench,sleaze]
        total += max(0,floor(numeric_modifier(damageModifier(el)) * max(0,100-resist) / 100.0));
    return total;
}
string dz_rift_ready(location loc) {
    string reason = dz_rift_reason();
    if (reason != "") return reason;
    if (loc != dz_rift_entrance(get_property("shadowRiftIngress")) || !can_adventure(loc))
        return "Entrance changed or unavailable.";
    if (get_property("noncombatForcerActive").to_boolean()) return "Preserving a queued noncombat.";
    if (my_inebriety() > inebriety_limit() || have_effect($effect[Beaten Up]) > 0 || my_adventures() < 1)
        return "Check inebriety, health and adventures.";
    boolean[monster] foes = get_location_monsters(loc);
    if (count(foes) == 0) return "Unknown Rift opponents.";
    foreach m in foes {
        if (m.boss || !auto_isShadowRiftMonster(m)) return "Unexpected opponent " + m;
        // Mafia increments _shadowRiftCombats on entry, then recalculates stats.
        if (!dz_rift_can_hit(buffed_hit_stat(),monster_defense(m)+5,dz_rift_damage(m),monster_hp(m)+10,3))
            return "Need more accuracy or elemental weapon damage for " + m;
        if (my_hp() <= 5 * (5 + max(1,expected_damage(m)))) return "Low HP for " + m;
    }
    return "";
}
int dz_rift_last_hp = 0;
string dz_rift_combat(int round, monster enemy, string text) {
    if (!auto_isShadowRiftMonster(enemy) || enemy.boss || round >= 4 ||
        (round > 0 && monster_hp() >= dz_rift_last_hp) || my_hp() <= 2 * max(1,expected_damage()) ||
        !dz_rift_can_hit(buffed_hit_stat(),monster_defense(),dz_rift_damage(enemy),monster_hp(),4-round))
        abort("[Don Zombie] Stopped Rift combat to protect your horde. Finish in relay.");
    dz_rift_last_hp = monster_hp();
    return "attack with weapon";
}
boolean dz_rift_progress(int spent, int lost, int hordeCost, int newFights, int countdown) {
    return spent == 0 && lost <= 0 && hordeCost <= 0 && newFights == 1 && countdown == 1;
}
void dz_idle();
void dz_rift_free() {
    dz_guard();
    dz_idle();
    location loc = dz_rift_entrance(get_property("shadowRiftIngress"));
    int budget = min(11,have_effect($effect[Shadow Affinity]));
    if (budget <= 0) { print("[Don Zombie] " + dz_rift_reason(),"blue"); return; }
    for (int i=0; i<budget; i++) {
        dz_guard();
        string reason = dz_rift_ready(loc);
        if (reason != "") { print("[Don Zombie] " + reason,"blue"); return; }
        int affinity = have_effect($effect[Shadow Affinity]);
        int turns = my_turncount();
        int adv = my_adventures();
        int horde = my_mp();
        int fights = get_property("_shadowRiftCombats").to_int();
        int remaining = get_property("encountersUntilSRChoice").to_int();
        dz_rift_last_hp = 0;
        print("[Don Zombie] Free fight at " + loc + " | Affinity " + affinity,"blue");
        if (!adv1(loc,-1,"dz_rift_combat")) abort("[Don Zombie] Rift request failed. Check relay.");
        dz_idle();
        if (!dz_rift_progress(my_turncount()-turns,adv-my_adventures(),horde-my_mp(),
            get_property("_shadowRiftCombats").to_int()-fights,remaining-get_property("encountersUntilSRChoice").to_int()))
            abort("[Don Zombie] Free Rift progress unconfirmed or a resource was spent. No retry. Check relay.");
        if (have_effect($effect[Shadow Affinity]) >= affinity) {
            print("[Don Zombie] Shadow Affinity did not count down. Stopping before another fight.","red");
            return;
        }
    }
    dz_rift_status();
}
""",
'dz_skills.inc': r"""    buffer page = visit_url("campground.php?action=grave");
    int bought = 0;
    // Hunger for healing / capacity and initiative, then get zero-cost Plague Claws.
    // Continue to Ravenous Pounce before finishing Anger and Master.
    while (bought < 30) {
        string tree = "";
        boolean hunger = contains_text(page,"Focus on Hunger");
        boolean anger = contains_text(page,"Focus on Anger");
        if (hunger && !have_skill($skill[Insatiable Hunger])) tree = "Hunger";
        else if (anger && !have_skill($skill[Plague Claws])) tree = "Anger";
        else if (hunger) tree = "Hunger";
        else if (anger) tree = "Anger";
        else if (contains_text(page,"Focus on Master")) tree = "Master";
        if (tree == "") break;
        string old = page.to_string();
        page = visit_url("campground.php?whichtree=" + tree + "&preaction=zombieskill&value=Focus on " + tree);
        if (page.length() == 0 || page.to_string() == old)
            abort("[Don Zombie] Grave response unchanged. Check your zombie points in relay.");
        bought += 1;
    }
    return bought > 0;
""",
'dz_slope.ash': r"""// The left pole and supply list need the same hand. Pick a route before
// forcing any gear or spending a forced noncombat.
boolean dz_slope_list() {
    return dz_window(my_level(),$location[The eXtreme Slope].wanderers,dz_state());
}
string dz_slope_plan(boolean list, boolean skis, boolean winter, boolean released) {
    if (skis && !list) return "skis";
    if (winter) return "winter";
    // Work other quests while waiting for the deputy. If the rest of the
    // route dried up, collect the regular outfit before powerleveling.
    if (skis && list && !released) return "defer";
    return "collect";
}
boolean dz_wearing_skis() {
    foreach it in $items[McHugeLarge duffel bag,McHugeLarge right pole,McHugeLarge left pole,McHugeLarge left ski,McHugeLarge right ski]
        if (!have_equipped(it)) return false;
    return true;
}
void dz_check_slope(location place) {
    if (place != $location[The eXtreme Slope] || get_property("questL08Trapper") != "step2") return;
    if (is_wearing_outfit("eXtreme Cold-Weather Gear") || dz_wearing_skis()) return;
    // Missing regular pieces are intentional only while collecting the outfit.
    if (possessOutfit("eXtreme Cold-Weather Gear",true) || (!dz_slope_list() && auto_haveMcHugeLargeSkis()))
        abort("[Don Zombie] Incomplete Slope outfit after preparation. Check equipment overrides in relay before spending another turn.");
}
""",
'dz_tests.ash': r"""// Pure tests. No requests, writes, equipment changes or adventures.
void dz_expect(boolean pass, string test) {
    if (!pass) abort("[Don Zombie] Test failed: " + test);
}
void dz_tests() {
    string win = "<!--WINWINWIN-->";
    string found = "Yay! You found those <b>Sheriff pistol</b> supplies for the clan photo booth!";
    dz_expect(dz_next("requested","start scrounging supplies for your clan photo booth") == "primed", "check acknowledged");
    dz_expect(dz_next("requested","nothing happened") == "requested","unknown check");
    dz_expect(dz_next("requested","already gathered enough supplies from this foe") == "unlocked","already unlocked");
    dz_expect(dz_next("primed",win+found) == "donated","final message");
    dz_expect(dz_next("requested",found+win) == "donated","same-round kill");
    dz_expect(dz_next("primed",found) != "donated","receipt without victory");
    dz_expect(dz_next("primed",win+"hunter brain") == "unverified","kill alone");
    dz_expect(dz_next("primed",win+replace_string(found,"pistol","badge")) == "unverified","wrong prop");
    dz_expect(dz_next("primed","<!--LOSELOSELOSE-->") == "waiting","lost fight");
    dz_expect(dz_next("donated",win) == "donated","duplicate event");
    dz_expect(dz_hunter_level(1213) == 0 && dz_hunter_level(1219) == 7 && dz_hunter_level(1220) == 8 && dz_hunter_level(1221) == 9,"hunter IDs");
    dz_expect(!dz_window(7,true,"waiting") && dz_window(8,true,"waiting") && dz_window(11,true,"waiting"),"level window");
    dz_expect(!dz_window(10,false,"waiting") && !dz_window(8,true,"donated") && !dz_window(9,true,"unlocked"),"release off-hand");
    dz_expect(dz_effective_pistol("waiting",true) == "donated","manual donation on a mid-run start");
    dz_expect(dz_effective_pistol("unverified",true) == "donated" && dz_effective_pistol("unverified",false) == "unverified","manual review is temporary");
    dz_expect(dz_effective_pistol("donated",false) == "donated" && dz_effective_pistol("unlocked",true) == "unlocked","keep confirmed results");
    dz_expect(dz_effective_pistol("waived",false) == "waived","restore waiver when manual declaration ends");
    dz_expect(!dz_window(13,$location[The Haunted Boiler Room].wanderers,dz_effective_pistol("waiting",true)),"manual donation releases the Boiler Room off-hand");
    dz_expect(dz_window(13,$location[The Haunted Boiler Room].wanderers,dz_effective_pistol("waiting",false)),"unresolved Boiler Room still protects the list");
    string bowling = "5item,+200bonus familiar scrapbook,-off-hand, 1hand,+equip industrial fire extinguisher,+equip McHugeLarge left pole,+equip LED candle";
    string protectedGoal = dz_list_goals(bowling,true);
    dz_expect(dz_window(13,$location[The Hidden Bowling Alley].wanderers,"waiting") && !dz_window(13,true,"waived"),"bowling protection and waiver");
    dz_expect(protectedGoal == "5item,+200bonus familiar scrapbook,+equip industrial fire extinguisher,+equip LED candle,-off-hand,1hand","drop the pending pole, keep compatible gear");
    dz_expect(dz_list_goals(protectedGoal,true) == protectedGoal,"repeated finalization keeps one hand lock");
    dz_expect(dz_list_goals(bowling,false) == bowling,"no changes outside list protection");
    dz_expect(dz_list_goals("2Muscle experience percent,Mysticality experience percent,Moxie experience percent,",true) == "2Muscle experience percent,Mysticality experience percent,Moxie experience percent,-off-hand,1hand","stat-gain pass cannot swap in the scrapbook");
    dz_expect(dz_list_goals("HP 933min 933max, MP 142min 142max,-hat,",true) == "HP 933min 933max,MP 142min 142max,-hat,-off-hand,1hand","preserve hands when protecting HP and MP");
    dz_expect(dz_list_goals("+equip Apriling band quad tom,+equip candy cane sword cane",true) == "+equip candy cane sword cane,-off-hand,1hand","drop a two-hander and preserve the cane");
    dz_expect(dz_list_goals("equip Roman Candelabra,-equip familiar scrapbook,+1bonus The Eternity Codpiece",true) == "-equip familiar scrapbook,+1bonus The Eternity Codpiece,-off-hand,1hand","keep exclusions and Codpiece bonus");
    dz_expect(dz_list_conflict($slot[off-hand],$item[McHugeLarge left pole]),"post-combat cannot request the pole again");
    dz_expect(dz_list_conflict($slot[weapon],$item[Apriling band quad tom]) && !dz_list_conflict($slot[weapon],$item[industrial fire extinguisher]),"protect the list without clearing compatible weapons");
    dz_expect(!dz_list_conflict($slot[acc1],$item[spring shoes]) && !dz_list_conflict($slot[familiar],$item[LED candle]),"preserve other post-combat requests");
    dz_expect($location[Noob Cave].wanderers && !$location[The Dire Warren].wanderers,"zone flags");
    dz_expect($skill[Check for photo booth supplies].to_int() == 7533 && $item[photo booth supply list].to_int() == 11671,"Mafia IDs");
    string [int] choices;
    choices[1] = "Continue...";
    dz_expect(dz_class_option(choices,"Pastamancer") == 1,"story");
    choices[1] = "A Seal Clubber";
    choices[3] = "A Pastamancer";
    dz_expect(dz_class_option(choices,dz_class_name("pm")) == 3,"class");
    dz_expect(dz_class_option(choices,"Turtle Tamer") == 0 && dz_class_option(choices,"") == 0,"unknown class");
    choices[4] = "A Pastamancer";
    dz_expect(dz_class_option(choices,"Pastamancer") == 0,"ambiguous class");
    dz_expect(dz_class_name("wrong") == "" && count(dz_openers()) == 4,"configuration");
    dz_expect(dz_heart_skill($effect[Ultraheart]).to_int() == 7591 && dz_heart_key($effect[Ultraheart]) == "Buff","BUFF skill and counter");
    dz_expect(dz_heart_skill($effect[Best Pals]).to_int() == 7590 && dz_heart_key($effect[Best Pals]) == "Pals","BUDS skill and counter");
    dz_expect(dz_heart_skill($effect[Lucky!]).to_int() == 7589 && dz_heart_key($effect[Lucky!]) == "Luck","LUCK skill and counter");
    dz_expect(dz_heart_left("Buff",true,"0") == 5 && dz_heart_left("Pals",true,"4") == 1,"independent Heartstone limits");
    dz_expect(dz_heart_left("Pals",true,"5") == 0 && dz_heart_left("Buff",true,"5") == 0,"no sixth buff");
    dz_expect(dz_heart_left("Luck",true,"false") == 1 && dz_heart_left("Luck",true,"true") == 0,"LUCK uses a boolean");
    dz_expect(dz_heart_left("Buff",false,"0") == 0 && dz_heart_left("Luck",false,"false") == 0,"locked skills unavailable");
    dz_expect(dz_heart_left("Buff",true,"") == 0 && dz_heart_left("Pals",true,"-1") == 0 && dz_heart_left("Luck",true,"0") == 0,"ignore malformed counters");
    dz_expect(dz_heart_due($effect[Ultraheart],$effect[none],0,1,false),"refresh stats even without a familiar");
    dz_expect(!dz_heart_due($effect[Ultraheart],$effect[none],1,5,true),"last turn of Ultraheart still counts");
    dz_expect(!dz_heart_due($effect[Ultraheart],$effect[none],0,0,true),"no daily casts left");
    dz_expect(dz_heart_due($effect[Best Pals],$effect[none],0,4,true),"refresh Best Pals");
    dz_expect(!dz_heart_due($effect[Best Pals],$effect[none],0,4,false),"save BUDS without a familiar");
    dz_expect(!dz_heart_due($effect[Best Pals],$effect[none],1,4,true),"avoid stacking Best Pals");
    dz_expect(!dz_heart_due($effect[Lucky!],$effect[none],0,1,true),"routine prep never uses LUCK");
    dz_expect(dz_heart_due($effect[Lucky!],$effect[Lucky!],0,1,false),"quest explicitly needs Lucky");
    dz_expect(!dz_heart_due($effect[Lucky!],$effect[Lucky!],1,1,true),"respect existing Lucky");
    dz_expect(!dz_heart_due($effect[Ultraheart],$effect[Lucky!],0,1,true),"clover request leaves other buffs alone");
    dz_expect(!dz_heart_due($effect[Best Pals],$effect[Ultraheart],0,1,true),"individual provider requests stay separate");
    dz_expect(!dz_heart_due($effect[Bloodbathed],$effect[none],0,1,true),"no unrelated effects");
    dz_expect($skill[BCZ: Blood Bath].to_int() == 7574 && $effect[Bloodbathed].to_int() == 3042, "BCZ IDs");
    dz_expect(dz_bath_bonus(8) == 40 && dz_bath_bonus(15) == 75 && dz_bath_bonus(20) == 75, "ML scales and caps");
    dz_expect(dz_bath_cost(0) == 11 && dz_bath_cost(1) == 23 && dz_bath_cost(2) == 37, "early cost");
    dz_expect(dz_bath_cost(3) == 110 && dz_bath_cost(4) == 230 && dz_bath_cost(5) == -1, "expensive tier");
    dz_expect(dz_bath_limit("") == 3 && dz_bath_limit("5") == 5 && dz_bath_limit("9") == 0, "BCZ settings");
    dz_expect(dz_bath_reason(8,0,3,12,0,60,100,false) == "", "exact ML cap");
    dz_expect(dz_bath_reason(8,0,3,12,0,61,100,false) == "ML limit", "over cap");
    dz_expect(dz_bath_reason(8,0,3,12,0,-50,0,false) == "ML limit", "zero cap");
    dz_expect(dz_bath_reason(8,0,3,11,0,0,100,false) == "protect current level", "avoid losing level");
    dz_expect(dz_bath_reason(8,0,3,12,1,0,100,false) == "already active", "do not extend");
    dz_expect(dz_bath_reason(8,0,3,12,0,0,100,true) == "noncombat priority", "skip noncombat");
    dz_expect(dz_bath_reason(8,0,0,12,0,0,100,false) == "disabled", "off");
    dz_expect(dz_bath_reason(8,-1,3,12,0,0,100,false) == "unknown cast count", "invalid counter");
    dz_expect(dz_bath_reason(10,3,3,500,0,0,100,false) == "daily limit", "default budget");
    dz_expect(dz_bath_reason(9,3,5,500,0,0,100,false) == "wait for level 10", "no expensive cast early");
    dz_expect(dz_bath_reason(10,4,5,231,0,0,100,false) == "", "optional fifth cast");
    dz_expect(dz_bath_confirmed(0,1,30) && !dz_bath_confirmed(0,0,30) && !dz_bath_confirmed(0,1,0), "BCZ receipt");
    string doubled = dz_train_layout(true,true,true,true,8);
    dz_expect(dz_train_valid(doubled) && contains_text(doubled,"coal_hopper,trackside_diner"),"double the diner");
    dz_expect(contains_text(doubled,"ore_hopper,water_bridge") && contains_text(doubled,"logging_mill"),"quest stations");
    dz_expect(dz_train_id("coal_hopper") == 8 && dz_train_id("trackside_diner") == 19,"train piece IDs");
    dz_expect(!dz_train_valid(replace_string(doubled,"ore_hopper","meat_mine")) && !dz_train_valid("unknown"),"reject malformed layouts");
    dz_expect(dz_train_wait(0,-40)==0 && dz_train_wait(3,3)==40 && dz_train_wait(42,3)==1 && dz_train_wait(43,3)==0,"configuration cooldown");
    dz_expect(dz_diner_distance(doubled,0)==4 && dz_diner_distance(doubled,3)==1 && dz_diner_distance(doubled,4)==8,"Diner countdown");
    dz_expect(dz_diner_distance(doubled,11)==1 && dz_diner_distance("",0)==0,"wrapped countdown");
    dz_expect(dz_double_food("auto",4,3) && !dz_double_food("auto",4,4) && !dz_double_food("auto",0,0), "high quality food deficit");
    dz_expect(dz_double_food("brains",0,0) && !dz_double_food("off",3,0),"forced layout");
    dz_expect(contains_text(dz_train_layout(false,true,true,true,10),"coal_hopper,brawn_silo"),"early leveling");
    dz_expect(contains_text(dz_train_layout(false,true,true,true,11),"coal_hopper,logging_mill"),"bridge boost");
    dz_expect(contains_text(dz_train_layout(true,false,false,false,12),"groin_silo,tower_sewage"),"no ore or ML");
    string diner = "Your toy train moves ahead to the <b>Trackside Diner</b>. What a coincidence, the diner is serving more of that food you just found! ";
    dz_expect(dz_diner_amount(diner+"You acquire an item: <b>hunter brain</b>")==1,"single hunter brain");
    dz_expect(dz_diner_amount(diner+"You acquire <b>2 hunter brains</b>")==2,"double hunter brains");
    dz_expect(dz_diner_amount(diner+"You acquire an item: hunter brain (2)")==2,"stacked hunter brains");
    string one = "You acquire an item: <b>hunter brain</b>";
    dz_expect(dz_diner_amount(diner+one+one)==2 && dz_diner_amount(diner+one+win+one)==1,"two Diner tables or one plus a natural drop");
    dz_expect(dz_diner_amount(diner+"You acquire an item: boss brain (2)")==0,"boss brains excluded");
    dz_expect(dz_diner_amount(diner+"You acquire an item: good brain")==0,"regular brains excluded");
    dz_expect(dz_diner_amount(diner+"You acquire an item: toast. You acquire an item: hunter brain")==0,"ordinary drop excluded");
    dz_expect(dz_diner_amount("Your toy train moves ahead to the Trackside Diner. Somebody dropped some food by the tracks. You acquire an item: hunter brain")==0,"fallback excluded");
    dz_expect(dz_diner_amount("You acquire an item: hunter brain")==0,"missing Diner excluded");
    string loot = win + "You acquire an item: <b>hunter brain</b>";
    dz_expect(dz_diner_amount(diner+loot)==0 && dz_hunter_drop(1220,diner+loot),"post-win drop distinct from payout");
    dz_expect(!dz_hunter_drop(1220,diner+"You acquire an item: hunter brain"+win),"opening payout alone cannot queue");
    dz_expect(dz_hunter_drop(1213,loot) && dz_hunter_drop(1227,loot) && !dz_hunter_drop(100,loot),"only hunter drops");
    dz_expect(!dz_hunter_drop(1214,win+"You acquire an item: boss brain") && !dz_hunter_drop(1214,"You acquire an item: hunter brain"),"no boss or unresolved drop");
    string cheese = "You acquire an item: <b>goat cheese</b>";
    dz_expect(dz_other_food(win+cheese) && !dz_other_food(cheese+win),"food after a win versus stolen food");
    dz_expect(!dz_other_food(win+one+"You acquire an item: <b>boss brain</b>You acquire an item: <b>good brain</b>"),"brains do not displace the target");
    boolean aligned = true;
    for pos from 0 to 15 {
        string rotated = dz_coal_next(doubled,pos);
        aligned = aligned && dz_train_valid(rotated) && dz_diner_doubled(rotated) && dz_diner_distance(rotated,pos)==2;
    }
    dz_expect(aligned, "coal then Diner in all eight positions, including wraparound");
    dz_expect(!dz_diner_doubled(dz_train_layout(false,true,true,true,10)), "normal Diner is not doubled");
    dz_expect(dz_food_free($location[The Haunted Gallery]) && !dz_food_free($location[The Goatlet]) && !dz_food_free($location[none]),"known food drops and empty data");
    string [int,string] tasks;
    tasks[0,"auto_earlyRoutingHandling"] = "";
    tasks[1,"L8_trapperQuest"] = "testCondition";
    tasks[2,"L3_tavern"] = "otherCondition";
    tasks[3,"L13_towerAscent"] = "";
    string [int,string] safe = dz_train_tasks(tasks,"protect");
    dz_expect(count(safe)==4 && safe[1,"L3_tavern"]=="otherCondition" && safe[2,"L8_trapperQuest"]=="testCondition","preserve quest conditions and no extra fights");
    dz_expect(dz_train_tasks(tasks,"coal")[1,"L8_trapperQuest"]=="testCondition" && dz_train_tasks(tasks,"")[2,"L3_tavern"]=="otherCondition","coal and normal order");
    item [int] mounted;
    mounted[1] = $item[blood cubic zirconia];
    mounted[2] = $item[Peridot of Peril];
    mounted[3] = $item[Heartstone];
    mounted[4] = $item[massive gemstone];
    mounted[5] = $item[none];
    int [item] bag;
    bag[$item[massive gemstone]] = 4;
    bag[$item[giant pearl]] = 2;
    bag[$item[glacial sapphire]] = 2;
    bag[$item[big bumboozer marble]] = 2;
    item [int] speed = dz_plan_cod("items",mounted,bag);
    dz_expect(dz_copies(speed,$item[massive gemstone])==5 && dz_cod_mod(speed,"Item Drop")==50,"five massive gemstones including one already mounted");
    item [int] billiards = dz_plan_cod("pool",mounted,bag);
    dz_expect(billiards[4] == mounted[4] && dz_cod_mod(billiards,"Item Drop")==30 && dz_cod_mod(billiards,"Pool Skill")==2,"pool preset and socket retention");
    item [int] frost = dz_plan_cod("cold",mounted,bag);
    dz_expect(dz_cod_mod(frost,"Item Drop")==30 && dz_cod_mod(frost,"Cold Resistance")==4,"cold preset");
    item [int] fast = dz_plan_cod("init",mounted,bag);
    dz_expect(dz_cod_mod(fast,"Item Drop")==30 && dz_cod_mod(fast,"Initiative")==22,"initiative preset");
    dz_expect(bag[$item[massive gemstone]]==4 && mounted[1]==$item[blood cubic zirconia],"preview leaves inputs intact");
    int [item] spares;
    spares[$item[blood cubic zirconia]] = 1;
    spares[$item[Peridot of Peril]] = 1;
    spares[$item[Heartstone]] = 1;
    item [int] partial = dz_plan_cod("items",mounted,spares);
    dz_expect(dz_copies(partial,$item[none])==4 && partial[4]==mounted[4],"automatic pulls stay loose even without replacements");
    item [int] again = dz_plan_cod("pool",billiards,spares);
    boolean same = true;
    for i from 1 to 5 if (again[i]!=billiards[i]) same=false;
    dz_expect(same,"repeat prep keeps all matching sockets in place");
    mounted[2]=$item[steely marble];
    spares[$item[giant pearl]]=1;
    partial = dz_plan_cod("items",mounted,spares);
    dz_expect(partial[2]==mounted[2] && dz_copies(partial,$item[giant pearl])==1 && dz_copies(partial,$item[none])==2,"preserve other gems if short");
    string boosted = dz_cod_bonus("1.5item, meat",speed);
    dz_expect(contains_text(boosted,"+1bonus The Eternity Codpiece") && dz_cod_bonus(boosted,speed)==boosted,"one candidate for positive item goals");
    dz_expect(dz_cod_bonus("-item, -5ml, -tie",speed)=="-item, -5ml, -tie","ignore negative goals");
    dz_expect(dz_cod_bonus("item, -equip The Eternity Codpiece",speed)=="item, -equip The Eternity Codpiece","honor exclusions");
    dz_expect(dz_cod_bonus("5cold res",speed)=="5cold res" && contains_text(dz_cod_bonus("5cold res",frost),"bonus"),"consider cold resistance when supported");
    dz_expect(contains_text(dz_cod_bonus("100 init",fast),"bonus") && contains_text(dz_cod_bonus("250pool skill",billiards),"bonus"),"initiative and pool candidates");
    dz_expect(!dz_cod_page("no sockets"),"reject missing socket forms");
    // The Arena is reachable initially on the frat side. The other initial
    // tasks (junkyard and lighthouse) were complete at 1,319 flyer ML.
    dz_expect(dz_arena_only("fratboy",0,31,6) && dz_flyer_try(1319,true,0),"turn 399 Arena stall");
    dz_expect(!dz_arena_only("fratboy",0,31,2) && !dz_arena_only("fratboy",0,31,4),"let lighthouse and junkyard go first");
    dz_expect(dz_arena_only("fratboy",63,31,6) && !dz_arena_only("fratboy",64,31,6),"respect orchard unlock");
    dz_expect(dz_arena_only("fratboy",191,31,14) && !dz_arena_only("fratboy",192,31,14),"respect nuns unlock");
    dz_expect(dz_arena_only("fratboy",457,63,30) && !dz_arena_only("fratboy",458,63,30),"respect planned farm");
    dz_expect(!dz_arena_only("hippy",457,63,31) && dz_arena_only("hippy",458,63,31),"hippy Arena unlock");
    dz_expect(!dz_arena_only("fratboy",0,6,6) && !dz_arena_only("fratboy",0,31,7),"skipped and completed Arena");
    dz_expect(!dz_arena_only("fratboy",1000,31,30) && !dz_arena_only("unknown",0,31,6),"no boss or unknown-side override");
    dz_expect(dz_war_flyer("fratboy")==$item[rock band flyers] && dz_war_flyer("hippy")==$item[jam band flyers],"correct band per uniform");
    dz_expect(dz_flyer_try(9999,true,1) && !dz_flyer_try(10000,true,0),"leave turn-in to the war quest");
    dz_expect(!dz_flyer_try(1319,false,0) && !dz_flyer_try(1319,true,2),"missing flyers and stalled flyer attempts");
    // At 64 with three frat credits, a hippy Orchard is closed. Only the
    // Nuns can still be added if the Farm also went to the hippies.
    dz_expect(dz_war_waits(64,31,7) == 8 && dz_war_waits(64,23,7) == 0,"exclude an opposing Orchard at 64");
    dz_expect(dz_war_waits(191,23,7) == 0 && dz_war_waits(192,23,7) == 16,"Nuns unlock with three actual bonuses");
    dz_expect(dz_war_waits(458,23,23) == 0 && dz_war_waits(458,55,23) == 32,"distinguish a closed Farm from an open Farm");
    dz_expect(dz_war_waits(458,15,15) == 0 && !dz_arena_only("hippy",458,15,15),"hippy route with opposing Junkyard and Arena");
    dz_expect(dz_field_uniform(dz_field("fratboy")) == "Frat Warrior Fatigues","frat uniform on the frat route");
    dz_expect(dz_field_uniform(dz_field("hippy")) == "War Hippy Fatigues","hippy uniform on the hippy route");
    dz_expect(dz_field("unknown") == $location[none] && dz_field_uniform($location[Sonofa Beach]) == "","no implicit side or uniform outside the battlefield");
    string candyMap = "lDlDDllllDlD";
    dz_expect(dz_dark_houses(candyMap)==5 && dz_dark_houses("lDlDDlllldlD")==4,"count only unused dark houses from the turn 399 map");
    dz_expect(dz_dark_houses("dddddlllllll")==0 && dz_dark_houses("lllD")==0 && dz_dark_houses("DDDDDDDDDDDX")==0,"ignore completed and malformed blocks");
    dz_expect(dz_dark_houses("LLLDLDLdSDDL")==4,"star houses are not fights");
    string liveHouse = "<a href=choice.php?whichchoice=804&option=3&whichhouse=1><img  src='/trickortreat/house_d4.gif'></a>";
    dz_expect(dz_house(liveHouse,candyMap,"D")==1,"match a live dark house");
    dz_expect(dz_house(liveHouse,"ldlDDllllDlD","D")==-1 && dz_house(liveHouse,candyMap,"L")==-1,"reject a used or wrong house");
    dz_expect(dz_house(replace_string(liveHouse,"house=1","house=11"),candyMap,"D")==11,"house 1 and house 11 are distinct");
    dz_expect(dz_house("Whoops! You're not actually in a choice adventure",candyMap,"D")==-1,"no selection on missing choice");
    dz_expect(dz_can_leave_block(804,0,false,false,false) && !dz_can_leave_block(600,0,false,false,false) && !dz_can_leave_block(806,0,false,false,false),"resume leaves only the block overview");
    dz_expect(!dz_can_leave_block(804,1,false,false,false) && !dz_can_leave_block(804,0,true,false,false),"do not interrupt combat or a multi-fight");
    dz_expect(!dz_can_leave_block(804,0,false,true,false) && !dz_can_leave_block(804,0,false,false,true),"do not interrupt a fight-choice chain");
    location plains = dz_rift_entrance("plains");
    location pyramid = dz_rift_entrance("pyramid");
    string brick = "shadow brick";
    dz_expect(plains == $location[Shadow Rift (The Nearby Plains)] && pyramid == $location[Shadow Rift (The Ancient Buried Pyramid)],"selected entrance retained");
    dz_expect(dz_rift_entrance("") == $location[none] && dz_rift_entrance("bad") == $location[none],"never guess a Rift");
    boolean[location] entrances;
    foreach key in $strings[desertbeach,forestvillage,mclargehuge,beanstalk,manor3,8bit,pyramid,giantcastle,woods,hiddencity,cemetery,plains,town_right]
        entrances[dz_rift_entrance(key)] = true;
    dz_expect(count(entrances)==13 && !(entrances contains $location[none]),"distinct named Rift entrances");
    boolean covered = true;
    foreach r in auto_allRifts() if (!(entrances contains r) || !dz_is_rift(r)) covered = false;
    dz_expect(covered && dz_is_rift($location[Shadow Rift]) && !dz_is_rift($location[Noob Cave]),"named and generic Rift guard");
    dz_expect(auto_isShadowRiftMonster($monster[shadow slab]) && auto_isShadowRiftMonster($monster[shadow orrery]) && !auto_isShadowRiftMonster($monster[Your Shadow]),"protect the tower shadow route");
    dz_expect(dz_rift_reason("started",0,3,false,pyramid,"items",brick)!="","no paid continuation of unfinished quest");
    dz_expect(dz_rift_reason("started",1,1,false,pyramid,"items",brick)=="","last free fight for matching drop");
    dz_expect(dz_rift_reason("started",11,11,false,plains,"items",brick)!="","wrong entrance for item target");
    dz_expect(dz_rift_reason("started",1,1,false,plains,"artifact","shadow heart")=="","artifact at chosen entrance");
    dz_expect(dz_rift_reason("started",5,0,false,plains,"artifact","shadow heart")!="","leave choice to player");
    dz_expect(dz_rift_reason("started",5,1,true,plains,"artifact","shadow heart")!="","preserve lodestone");
    dz_expect(dz_rift_reason("started",5,1,false,pyramid,"entity","shadow spire")!="","no entity quest");
    dz_expect(dz_rift_reason("step1",7,1,false,pyramid,"items",brick)!="" && dz_rift_reason("unstarted",7,1,false,pyramid,"items",brick)!="","no restart, hand-in or reaccept");
    dz_expect(!dz_rift_target($location[Shadow Rift],"items",brick) && !dz_rift_target($location[none],"artifact","shadow heart"),"no fallback to generic Rift");
    dz_expect(!dz_rift_can_hit(125,100,0,100,3) && !dz_rift_can_hit(124,100,50,100,3),"reject physical only or poor accuracy");
    dz_expect(dz_rift_can_hit(125,100,40,120,3) && !dz_rift_can_hit(125,100,40,121,3),"check against scaled HP");
    dz_expect(!dz_rift_can_hit(200,100,90,80,0),"Rift round limit");
    dz_expect(dz_rift_progress(0,0,0,1,1) && !dz_rift_progress(0,0,0,0,0) && !dz_rift_progress(0,0,0,1,0),"both combat counters must advance");
    dz_expect(!dz_rift_progress(1,0,0,1,1) && !dz_rift_progress(0,1,0,1,1) && !dz_rift_progress(0,0,5,1,1),"stop on turns, adventures or horde spent");
    dz_expect(dz_diary_stage("step2","started","unstarted","unstarted","unstarted"),"resume with both Copperheads missing");
    dz_expect(dz_diary_stage("step2","unstarted","unstarted","finished","unstarted"),"only Ron missing");
    dz_expect(dz_diary_stage("step2","started","unstarted","unstarted","step2"),"only Shen missing");
    dz_expect(!dz_diary_stage("step1","unstarted","unstarted","unstarted","unstarted"),"leave first diary read to normal routing");
    dz_expect(!dz_diary_stage("step2","started","unstarted","step1","started"),"both Copperhead quests active");
    dz_expect(!dz_diary_stage("step2","step1","unstarted","unstarted","unstarted"),"already arranged photos");
    dz_expect(!dz_diary_stage("step2","started","started","unstarted","unstarted"),"already in pyramid");
    dz_expect(!dz_diary_stage("finished","started","unstarted","unstarted","unstarted"),"Council hand-in complete");
    dz_expect(dz_charm_conflict("unstarted","started",true,false),"do not restart Shen with his charm");
    dz_expect(dz_charm_conflict("finished","unstarted",false,true),"do not restart Ron with his charm");
    dz_expect(!dz_charm_conflict("finished","unstarted",true,false),"Shen charm and completed quest agree");
    dz_expect(dz_resume_after_bed(1,22,2,4,4,false,false),"turn gain exactly at drinking limit");
    dz_expect(!dz_resume_after_bed(1,22,2,8,4,false,false),"nightcap turns blocked by overdrinking");
    dz_expect(!dz_resume_after_bed(1,2,2,1,4,false,false),"respect adventure reserve at bedtime");
    dz_expect(!dz_resume_after_bed(1,22,2,0,4,true,false),"respect done for today");
    dz_expect(!dz_resume_after_bed(1,22,2,0,4,false,true),"respect rollover stop");
    dz_expect(!dz_resume_after_bed(22,22,2,4,4,false,false),"do not retry unchanged bedtime");
    dz_expect(contains_text(dz_organ_line(22,20,20,8,4),"overdrunk by 4"),"display blocked nightcap adventures");
    dz_expect(!contains_text(dz_organ_line(22,15,20,4,4),"overdrunk"),"at drinking limit may still adventure");
    string wings = "+750bonus pegasus petasus";
    dz_expect(dz_petasus_goal("5item,mainstat") == "5item,mainstat," + wings,"ordinary adventure prefers the hat");
    dz_expect(dz_petasus_goal("5item,") == "5item," + wings,"trailing separator");
    dz_expect(dz_petasus_goal(wings) == wings,"one petasus preference per outfit");
    dz_expect(dz_petasus_goal("hp, -HAT") == "hp, -HAT","locked hat");
    dz_expect(dz_petasus_goal("hp,+equip beer helmet") == "hp,+equip beer helmet","frat uniform hat");
    dz_expect(dz_petasus_goal("item,equip Mohawk wig") == "item,equip Mohawk wig","castle wig");
    dz_expect(dz_petasus_goal("item,+outfit eXtreme Cold-Weather Gear") == "item,+outfit eXtreme Cold-Weather Gear","explicit outfit");
    dz_expect(dz_petasus_goal("item,-equip Pegasus petasus") == "item,-equip Pegasus petasus","named exclusion");
    dz_expect(dz_petasus_goal("item,-equip 12531") == "item,-equip 12531","numeric exclusion");
    dz_expect(dz_petasus_goal("item,-equip beer helmet") == "item,-equip beer helmet," + wings,"unrelated hat exclusion");
    dz_expect(dz_petasus_goal("item,+equip The Eternity Codpiece,-off-hand,1hand") == "item,+equip The Eternity Codpiece,-off-hand,1hand," + wings,"preserve Codpiece and pistol protection");
    dz_expect(dz_petasus_goal("cold res 3min,HP") == "cold res 3min,HP","preserve resistance minimum");
    dz_expect(dz_petasus_goal("item, HP 450 min") == "item, HP 450 min","preserve HP minimum");
    dz_expect(dz_petasus_goal("1000spooky res,1000cold res,10hp") == "1000spooky res,1000cold res,10hp","preserve Twin Peak gear");
    dz_expect(dz_petasus_goal("2000Cold Resistance 5max") == "2000Cold Resistance 5max","preserve cold resistance target");
    string standard = "5item,0.5all res,0.1da 1000max,4hp regen";
    dz_expect(dz_petasus_goal(standard) == standard + "," + wings,"normal weighted goals still prefer the hat");
    dz_expect(!dz_petasus_ready($item[none]),"unrecognized hat unavailable");
    dz_expect(dz_ordinary_target($monster[Eldritch Tentacle]) && dz_ordinary_target($monster[eXtreme Orcish snowboarder]),"ordinary melee candidates");
    dz_expect(!dz_ordinary_target($monster[none]) && !dz_ordinary_target($monster[Groar]) && !dz_ordinary_target($monster[shadow slab]),"unknown, boss and Rift guards");
    dz_expect(!dz_ordinary_target(to_monster(1220)) && !dz_ordinary_target(to_monster(1214)) && !dz_ordinary_target(to_monster(1227)),"no extra swing on hunters");
    string swings = "(dzSwing:1974:5:186)(last attempt)(dzSwing:1974:6:108)";
    string attacks = "sk12012;attack;attack;attack;attack;";
    dz_expect(dz_close_finish(swings,attacks,1974,7,32),"tentacle within one ordinary attack");
    dz_expect(!dz_close_finish(swings+"(dzFinish)",attacks,1974,7,32),"only one extra swing");
    dz_expect(!dz_close_finish(swings,attacks,1974,7,0) && !dz_close_finish(swings,attacks,1974,7,-1),"invalid monster HP");
    dz_expect(!dz_close_finish(swings,attacks,1974,7,55),"leave a damage margin");
    dz_expect(!dz_close_finish(swings,attacks,1974,8,20) && !dz_close_finish(swings,attacks,1154,7,20),"stale fight or round");
    dz_expect(!dz_close_finish(swings,"sk12012;attack;",1974,7,32) && !dz_close_finish(swings,attacks+"it7383;",1974,7,32),"two consecutive weapon actions required");
    dz_expect(!dz_close_finish("(last attempt)(dzSwing:1974:6:108)",attacks,1974,7,32),"insufficient history");
    dz_expect(!dz_close_finish("(dzSwing:1974:5:186)(dzSwing:1974:6:108)",attacks,1974,7,32),"normal combat stays in Autoscend");
    dz_expect(!dz_close_finish("(last attempt)(dzSwing:1:6:145)(dzSwing:1:7:138)",attacks,1,8,131),"low damage is not a near win");
    dz_expect(!dz_close_finish("(last attempt)(dzSwing:1:6:145)(dzSwing:1:7:145)",attacks,1,8,20),"one large hit after a miss");
    boolean waiting = dz_window(9,$location[The eXtreme Slope].wanderers,"waiting");
    dz_expect(waiting && dz_slope_plan(waiting,true,false,false) == "defer","unfinished deputy and ski route with other quests");
    dz_expect(dz_slope_plan(waiting,true,true,false) == "winter","regular outfit works with list and skis in inventory");
    dz_expect(dz_slope_plan(waiting,true,false,true) == "collect","collect compatible outfit if no other work");
    dz_expect(dz_slope_plan(waiting,true,true,true) == "winter","finish regular route before powerleveling");
    dz_expect(dz_slope_plan(waiting,false,false,false) == "collect" && dz_slope_plan(waiting,false,true,false) == "winter","normal route without skis");
    dz_expect(dz_slope_plan(dz_window(9,true,"donated"),true,false,false) == "skis","donation releases both poles");
    dz_expect(dz_slope_plan(dz_window(9,true,"waived"),true,true,false) == "skis" && dz_slope_plan(dz_window(9,true,"unlocked"),true,false,true) == "skis","waived and already unlocked");
    dz_expect(dz_slope_pending(8,0) && dz_slope_pending(9,1) && dz_slope_pending(9,2),"hold XP bath from Trapper through slope");
    dz_expect(!dz_slope_pending(7,-1) && !dz_slope_pending(9,3) && !dz_slope_pending(11,999),"release XP hold after mountain");
    dz_expect(dz_projected_hit(8,82,95,0) == 8,"do not count existing ML twice");
    dz_expect(dz_projected_hit(8,82,95,45) == 52,"blood bath crosses Moxie threshold");
    dz_expect(dz_projected_hit(8,82,150,45) == 20,"Moxie covers increased attack");
    dz_expect(dz_projected_hit(8,128,92,4) == 13,"add just the incremental hit when already above Moxie");
    dz_expect(dz_defensive_ml($location[The eXtreme Slope],false),"reduce existing Slope ML");
    dz_expect(!dz_defensive_ml($location[Oil Peak],true) && !dz_defensive_ml($location[The Haunted Boiler Room],true),"preserve explicit ML zones");
    dz_expect(!dz_defensive_ml($location[The Boss Bat's Lair],false),"leave boss MCD alone");
    dz_expect(dz_skip_routine_bath($location[The Goatlet],0,false),"skip routine Blood Bath without a horde");
    dz_expect(dz_skip_routine_bath($location[The eXtreme Slope],5,false),"keep Slope noncombats");
    dz_expect(!dz_skip_routine_bath($location[The Goatlet],5,false) && dz_skip_routine_bath($location[The Goatlet],5,true),"normal ML and noncombat priorities");
    string [string] progress;
    dz_expect(dz_completed_council(progress) == "none yet","empty quest log");
    progress["L02Larva"] = "finished";
    progress["L07Cyrptic"] = "finished";
    progress["L08Trapper"] = "finished";
    progress["L10Garbage"] = "step9";
    progress["L11MacGuffin"] = "started";
    progress["M20Necklace"] = "finished";
    dz_expect(dz_completed_council(progress) == "Mosquito larva, Cyrpt, Trapper","only confirmed Council completions");
    dz_expect(dz_bells_plan("auto","auto",true,$item[none],false,false,true) == "install","Choir without train");
    dz_expect(dz_bells_plan("brains","",true,$item[none],false,false,true) == "install","no train in brains mode");
    dz_expect(dz_bells_plan("auto","AUTO",true,$item[none],false,true,true) != "install","train wins when both available");
    dz_expect(dz_bells_plan("auto","",true,$item[none],false,false,false) != "install","no usable Choir");
    dz_expect(dz_bells_plan("auto","auto",true,$item[none],true,false,true) != "install","daily change used");
    dz_expect(dz_bells_plan("auto","cmc",true,$item[none],false,false,true) != "install","respect explicit workshed");
    dz_expect(dz_bells_plan("auto","train",true,$item[none],false,false,true) != "install","respect explicit train");
    dz_expect(dz_bells_plan("auto","auto",false,$item[none],false,false,true) != "install","Choir disabled");
    dz_expect(dz_bells_plan("stock","auto",true,$item[none],false,false,true) != "install","stock workshed selection");
    dz_expect(dz_bells_plan("off","auto",true,$item[none],false,false,true) != "install","no setup in train off");
    dz_expect(dz_bells_plan("auto","auto",true,$item[model train set],false,false,true) == "keeping model train set","keep installed train");
    dz_expect(dz_bells_plan("auto","auto",true,$item[cold medicine cabinet],false,false,true) != "install","keep occupied shed");
    dz_expect(dz_choir() == $item[none] || dz_bells_plan("auto","auto",true,dz_choir(),true,false,false) == "tune","existing Choir can tune after a swap");
    dz_expect(dz_bells_muscle("0001000") && dz_bells_muscle("0001111") && !dz_bells_muscle("0001") && !dz_bells_muscle("0011000"),"recognize Muscle only");
    dz_expect(dz_bells_value('<div id="hb" data-value="125">') == 125 && dz_bells_target(125) == 13,"preserve selected demon");
    dz_expect(dz_bells_target(0) == 8 && dz_bells_target(15) == 15,"silent demon and active Muscle");
    dz_expect(dz_bells_target(dz_bells_value("missing")) == -1 && dz_bells_value('<div id="hb" data-value="128">') == -1,"reject unreadable Choir settings");
    boolean [item] pantry;
    boolean [item] store;
    dz_expect(dz_stew_plan(pantry,store,12) == "grove","unstocked Softcore can use Whitey's with pulls left");
    store[$item[wet stew]] = true;
    store[$item[stunt nuts]] = true;
    dz_expect(dz_stew_plan(pantry,store,0) == "grove","no pulls left");
    dz_expect(dz_stew_plan(pantry,store,1) == "pull base","one pull saves both base drops");
    pantry[$item[bird rib]] = true;
    pantry[$item[lion oil]] = true;
    dz_expect(dz_stew_plan(pantry,store,3) == "cook base","cook owned ingredients before pulling");
    pantry[$item[wet stew]] = true;
    dz_expect(dz_stew_plan(pantry,store,1) == "pull nuts","only pull missing nuts");
    dz_expect(dz_stew_plan(pantry,store,0) == "nuts","only farm missing nuts");
    pantry[$item[stunt nuts]] = true;
    dz_expect(dz_stew_plan(pantry,store,2) == "finish stew","cook final bowl directly");
    pantry[$item[wet stunt nut stew]] = true;
    dz_expect(dz_stew_plan(pantry,store,0) == "deliver","use completed stew first");
    pantry[$item[Mega Gem]] = true;
    dz_expect(dz_stew_plan(pantry,store,0) == "boss","never cook a second bowl for the boss");
    clear(pantry);
    store[$item[wet stew]] = false;
    store[$item[lion oil]] = true;
    store[$item[bird rib]] = true;
    dz_expect(dz_stew_plan(pantry,store,1) == "pull nuts","use last pull to skip a second zone");
    pantry[$item[bird rib]] = true;
    dz_expect(dz_stew_plan(pantry,store,1) == "pull oil","oil completes base");
    pantry[$item[bird rib]] = false;
    pantry[$item[lion oil]] = true;
    dz_expect(dz_stew_plan(pantry,store,1) == "pull rib","rib completes base");
    clear(store);
    dz_expect(dz_stew_plan(pantry,store,8) == "grove","missing ingredient despite spare pulls");
    pantry[$item[wet stew]] = true;
    dz_expect(dz_stew_plan(pantry,store,8) == "nuts","wet stew skips Grove even with no nuts in storage");
    dz_expect(dz_grove_victim($monster[white lion],false,false) == $monster[whitesnake],"club lion into snake");
    dz_expect(dz_grove_victim($monster[whitesnake],false,false) == $monster[white lion],"club snake into lion");
    dz_expect(dz_grove_victim($monster[white lion],true,false) == $monster[none],"save charge on final target");
    dz_expect(dz_grove_victim($monster[white chocolate golem],true,false) == $monster[white lion],"missing oil only");
    dz_expect(dz_grove_victim($monster[Knight in White Satin],false,true) == $monster[whitesnake],"missing rib only");
    dz_expect(dz_grove_victim(to_monster(1220),false,false) == $monster[none],"never club a deputy");
    dz_expect(dz_grove_victim($monster[white chocolate golem],true,true) == $monster[none],"save charge with both ingredients");
    print("[Don Zombie] PASS. All 275 offline checks passed.", "green");
}
""",
'dz_tools.ash': r"""// User-facing tools. Setup always borrows from the character's current clan.
void dz_idle() {
    if (current_round() > 0 || handling_choice() || in_multi_fight() || choice_follows_fight() || fight_follows_choice())
        abort("[Don Zombie] Finish the open encounter in relay first. Round " + current_round() +
            " | choice " + (handling_choice() ? last_choice() : 0) + " | multi-fight " + in_multi_fight() +
            " | choice after fight " + choice_follows_fight() + " | fight after choice " + fight_follows_choice());
}
boolean dz_can_leave_block(int choice, int round, boolean multi, boolean pendingChoice, boolean pendingFight) {
    return choice == 804 && round == 0 && !multi && !pendingChoice && !pendingFight;
}
void dz_resume_idle() {
    // Choice 804 is walk-away. Avoid submitting any option to a stale choice.
    if (handling_choice() && dz_can_leave_block(last_choice(),current_round(),in_multi_fight(),choice_follows_fight(),fight_follows_choice())) {
        print("[Don Zombie] Leaving the Trick-or-Treating map before continuing.", "blue");
        visit_url("main.php");
    }
    dz_idle();
}
void dz_need_booth() {
    if (get_clan_id() <= 0 || item_amount($item[Clan VIP Lounge key]) < 1)
        abort("[Don Zombie] Join the intended clan and have your Clan VIP Lounge key in inventory.");
    if (!(get_clan_lounge() contains $item[photo booth sized crate]))
        abort("[Don Zombie] No photo booth detected in your current VIP lounge. Check it in relay.");
}
void dz_list() {
    if (dz_have_list()) return;
    dz_need_booth();
    if (get_property("_photoBoothEquipment").to_int() >= 3)
        abort("[Don Zombie] All 3 prop picks are used. Wait until rollover for a new supply list.");
    if (!cli_execute("photobooth item list") || !dz_have_list())
        abort("[Don Zombie] Could not confirm a supply list. Check the clan photo booth.");
}
void dz_booth() {
    if (dz_done(dz_state())) return;
    dz_need_booth();
    if (!dz_done(dz_state())) dz_list();
    // One early Muscle buff, then reserve the remaining effect picks for -combat.
    if (my_level() < 8 && have_effect($effect[Towering Muscles]) == 0 && get_property("_photoBoothEffects").to_int() == 0)
        if (!cli_execute("photobooth effect tower") || have_effect($effect[Towering Muscles]) == 0)
            abort("[Don Zombie] Towering Muscles did not register. Inspect your booth before resuming.");
    int n = min(3,max(0,3-get_property("_photoBoothEffects").to_int()));
    for (int i=0; i<n; i++) {
        int before = have_effect($effect[Wild and Westy!]);
        if (!cli_execute("photobooth effect wild") || have_effect($effect[Wild and Westy!]) <= before)
            abort("[Don Zombie] Could not confirm Wild and Westy! Check the booth before resuming.");
    }
    // Never use picks on a locked prop or visit a different clan.
    foreach it in $items[fake arrow-through-the-head, astronaut helmet] {
        if (get_property("_photoBoothEquipment").to_int() >= 3) break;
        if (item_amount(it) + equipped_amount(it) > 0) continue;
        if (!cli_execute("photobooth item " + it) || item_amount(it) == 0)
            abort("[Don Zombie] Could not confirm " + it + ". Check the booth in relay.");
    }
}
void dz_boss_prep() {
    dz_idle();
    if (get_auto_attack() != 0) abort("Disable autoattack with autoattack 0 first.");
    dz_need_booth();
    dz_list();
    if (weapon_hands(equipped_item($slot[weapon])) > 1 && !equip($slot[weapon],$item[none]))
        abort("Change to a one-handed weapon.");
    if (!dz_armed()) equip($slot[off-hand],$item[photo booth supply list]);
    if (!dz_armed()) abort("Equip the supply list in your off-hand.");
    set_property("donZ_prepClan",get_clan_id());
    print("List equipped for " + get_clan_name() + ". Check your weapon. Start the fight manually and use don_zombie check before attacking.", "blue");
}
void dz_manual_check() {
    if (current_round() < 1 || !dz_armed()) abort("Need an active target fight and the list equipped.");
    int id = last_monster().id;
    if (id != 1220 && id != 698 && id != 1389 && id != -86) abort("Use only on the deputy, Mayor Ghost or Chester.");
    int clan = get_property("donZ_prepClan").to_int();
    if (id == 1220 && dz_current()) clan = get_property("donZ_clan").to_int();
    if (clan <= 0 || get_clan_id() != clan) abort("The current clan does not match your prep. Check in relay.");
    if (!combat_skill_available($skill[Check for photo booth supplies])) abort("The supply skill is unavailable or was already used.");
    string page = use_skill($skill[Check for photo booth supplies]);
    string t = dz_plain(page);
    if (dz_enough(t)) print("This prop is already unlocked.", "green");
    else if (dz_receipt(t,"pistol") || dz_receipt(t,"badge") || dz_receipt(t,"moustache")) print("Supply receipt confirmed.", "green");
    else if (dz_primed(t)) print("Supply check registered. Win in relay and look for the clan supplies message.", "blue");
    else abort("Could not verify the check. Inspect the fight in relay.");
}
void dz_pistol_config(string action) {
    if (action == "donated") {
        if (!dz_softcore_zombie()) abort("[Don Zombie] Declare a donation during a Softcore Zombie Slayer run.");
        dz_idle();
        set_property("_donZ_manualPistolScope",dz_pistol_scope());
        set_property("_manualPistolDonation",true);
    } else if (action == "off") {
        dz_clear_manual_pistol();
    }
    string note = dz_pistol_note();
    if (note != "") note += " | saved state " + dz_saved_pistol();
    print("[Don Zombie] Pistol " + dz_state() + note, "blue");
}
void dz_start(boolean waive) {
    if (my_path() != $path[Zombie Slayer] || my_class() != $class[Zombie Master] || in_hardcore() || get_property("kingLiberated").to_boolean())
        abort("[Don Zombie] Start a Softcore Zombie Slayer ascension first.");
    if (get_auto_attack() != 0) abort("Use autoattack 0 first. An autoattack can kill the deputy before the check.");
    if (get_property("auto_turbo").to_boolean()) abort("Use set auto_turbo = false before using this route.");
    if (waive) dz_idle();
    else dz_resume_idle();
    if (!waive && !dz_done(dz_state())) dz_need_booth();
    if (!dz_current()) {
        set_property("donZ_hunter",0);
        set_property("donZ_hunterTurn",0);
        set_property("donZ_pistol","waiting");
        set_property("donZ_turn",0);
        set_property("donZ_clan",get_clan_id());
        set_property("donZ_run",dz_run_key());
    }
    if (waive && !dz_done(dz_state())) dz_record("waived");
    dz_guard();
    if (!dz_done(dz_state())) dz_list();
    print("[Don Zombie] Run " + dz_run_key() + " | " + get_clan_name() + " | pistol " + dz_state() + " | " + pulls_remaining() + " pulls" + dz_pistol_note(), "blue");
}
item [int] dz_openers() {
    item [int] order;
    order[0]=$item[mafia thumb ring];
    order[1]=$item[replica bat-oomerang];
    order[2]=$item[etched hourglass];
    order[3]=$item[Buddy Bjorn];
    return order;
}
boolean dz_has_pull(item it) {
    if (storage_amount(it) < 1 || !is_unrestricted(it) || item_amount(it)+equipped_amount(it)>0) return false;
    return !contains_text(","+get_property("_roninStoragePulls")+",",","+it.to_int()+",");
}
// The total adventure counter includes turns gained from overdrinking.
string dz_organ_line(int turns, int full, int stomach, int drunk, int liver) {
    string line = "Adventures " + turns + " | fullness " + full + "/" + stomach +
        " | drunkenness " + drunk + "/" + liver;
    if (drunk > liver) return line + " | overdrunk by " + (drunk - liver) + ", regular questing blocked";
    return line + (drunk == liver ? " | at the drinking limit" : " | below the drinking limit");
}
void dz_organ_status() {
    if (my_path() != $path[Zombie Slayer]) return;
    print("[Don Zombie] " + dz_organ_line(my_adventures(), my_fullness(), fullness_limit(),
        my_inebriety(), inebriety_limit()), my_inebriety() > inebriety_limit() ? "red" : "blue");
}
void dz_war_status();
void dz_quest_status();
void dz_status() {
    print("Don Zombie 1.4.15  |  Softcore Zombie Slayer + clan photo booth", "blue");
    print(my_name() + " | " + my_path() + " | level " + my_level() + " | day " + my_daycount() + " | turns " + my_turncount() + (my_path() == $path[Zombie Slayer] ? "" : " | adventures " + my_adventures()));
    if (my_id().to_int() > 0) print("Clan " + get_clan_name() + " (#" + get_clan_id() + ") | autoattack " + get_auto_attack() + " | pulls " + pulls_remaining());
    dz_organ_status();
    dz_quest_status();
    dz_war_status();
    dz_rift_status();
    dz_cod_status();
    dz_heart_config("");
    dz_petasus_config("");
    dz_bath_status();
    dz_train_status();
    dz_bells_status();
    print("Props used " + get_property("_photoBoothEquipment").to_int() + "/3 | effects used " + get_property("_photoBoothEffects").to_int() + "/3 | list " + (dz_armed() ? "equipped" : (dz_have_list() ? "in inventory" : "absent")));
    dz_pistol_config("");
    if (dz_current()) {
        print("Pinned clan #" + get_property("donZ_clan") + " | saved state last changed at turn " + get_property("donZ_turn"));
        int h = get_property("donZ_hunter").to_int();
        if (h > 0) print("Highest observed hunter = " + (1212+h).to_monster() + " at turn " + get_property("donZ_hunterTurn"));
        if (h == 7 && my_level() >= 8 && !dz_done(dz_state())) print("The deputy is next in sequence. Keep the list equipped in wandering zones.", "blue");
    } else if (!dz_done(dz_state())) print("No local record for this ascension. Start before the deputy encounter.");
    print("Opening candidates in storage, in priority order (up to three on day one)");
    foreach i,it in dz_openers() if (dz_has_pull(it)) print("  " + it);
    print("Quest stock in Hagnk's. The route checks needs as you play.");
    foreach it in $items[smut orc keepsake box, pick-o-matic lockpicks, ring of detect boring doors, eleven-foot pole, goat cheese, wet stew, stunt nuts, bird rib, lion oil, drum machine, killing jar, stone wool, book of matches, mohawk wig, star chart]
        print("  " + it + " = " + storage_amount(it));
    print("don_zombie run  |  don_zombie run pm  |  don_zombie help");
}
void dz_help() {
    print("don_zombie status  -  current character, booth, pulls and progress");
    print("don_zombie run [sc|tt|pm|sa|db|at]  -  run or resume. No class code leaves the prism to you.");
    print("don_zombie finish pm  -  prism or choice 602 only. Substitute the desired class code.");
    print("don_zombie prep [items|pool|cold|init] [sim]  -  aftercore Codpiece setup and checks. Add sim to preview.");
    print("don_zombie prep raid  /  don_zombie check  -  equip a list before a raid, then check an open eligible fight.");
    print("don_zombie retry  -  after a confirmed escape or loss, re-arm this ascension. No adventures.");
    print("don_zombie pistol [donated|off]  -  show, declare or clear a manual donation. Expires at rollover or ascension.");
    print("don_zombie waive  -  permanently skip the remaining pistol check this ascension. No adventures.");
    print("don_zombie bells [auto|off]  -  show or set the Hell's Bell Choir fallback for Muscle. Default auto.");
    print("don_zombie train [auto|brains|stock|off]  -  show or set the Diner plan.");
    print("don_zombie heartstone [on|off]  -  maintain Ultraheart and Best Pals, save LUCK for clover requests. Default on.");
    print("don_zombie petasus [on|off]  -  prefer an on-hand Pegasus petasus while adventuring. Default on.");
    print("don_zombie ml [auto|off|0-5]  -  show or set the daily Blood Bath limit. Default 3.");
    print("don_zombie rift  -  show Rufus and entrance. Add free to attempt free fights now with your current gear.");
    print("don_zombie test  -  offline tests only");
}
""",
'dz_train.ash': r"""// Use the actual train counter, including free fights. trainsetPosition % 8 is the next slot.
string dz_train_mode() {
    string mode = get_property("donZ_trainMode");
    if (mode == "") return "auto";
    if ($strings[auto,brains,stock,off] contains mode) return mode;
    return "off";
}
int dz_train_wait(int pos, int last) {
    return min(40,max(0,40 - (pos-last)));
}
boolean dz_double_food(string mode, int room, int hunters) {
    return mode == "brains" || (mode == "auto" && room > hunters);
}
string dz_train_layout(boolean food, boolean timber, boolean ore, boolean ml, int level) {
    // A few fights before the first Diner allow time to get a food drop.
    string first = "brawn_silo,viewing_platform,coal_hopper,trackside_diner,logging_mill";
    if (!food) {
        if (level >= 11 && timber)
            first = "coal_hopper,logging_mill,brawn_silo,trackside_diner,viewing_platform";
        else first = "coal_hopper,brawn_silo,viewing_platform,trackside_diner,logging_mill";
    }
    return first + ",meat_mine," + (ore ? "ore_hopper" : "groin_silo") + "," + (ml ? "water_bridge" : "tower_sewage");
}
int dz_train_id(string piece) {
    switch (piece) {
        case "meat_mine": return 1;
        case "viewing_platform": return 3;
        case "logging_mill": return 6;
        case "coal_hopper": return 8;
        case "tower_sewage": return 9;
        case "water_bridge": return 13;
        case "groin_silo": return 14;
        case "brawn_silo": return 17;
        case "trackside_diner": return 19;
        case "ore_hopper": return 20;
    }
    return -1;
}
boolean dz_train_valid(string layout) {
    string [int] pieces = split_string(layout,",");
    boolean [int] seen;
    if (count(pieces) != 8) return false;
    foreach i,station in pieces {
        int id = dz_train_id(station);
        if (id < 1 || seen[id]) return false;
        seen[id] = true;
    }
    return true;
}
boolean dz_train_allow_ml() {
    if (get_property("auto_MLSafetyLimit") == "") return true;
    int limit = dz_bath_ceiling();
    int current = monster_level_adjustment();
    if (have_effect($effect[Troubled Waters]) > 0) current -= min(25,10+my_level());
    return limit > 0 && current + min(25,10+my_level()) <= limit;
}
// Put the pair in the next two slots without losing the quest stations.
string dz_coal_next(string plan, int pos) {
    string [int] pieces = split_string(plan,",");
    if (!dz_train_valid(plan) || !dz_diner_doubled(plan) || pos < 0) return plan;
    int coal = (dz_diner_distance(plan,0) + 6) % 8;
    string rotated = "";
    for i from 0 to 7
        rotated += (i == 0 ? "" : ",") + pieces[(coal+8+i-pos%8)%8];
    return rotated;
}
boolean dz_manage_train() {
    string mode = dz_train_mode();
    if (mode != "auto" && mode != "brains") return false;
    item want = LX_getDesiredWorkshed();
    if (want != $item[none] && want != $item[model train set]) return false;
    return get_workshed() == $item[model train set] && auto_is_valid($item[model train set]);
}
string dz_train_plan() {
    int room = max(0,fullness_limit() - my_fullness());
    // Boss brains are edible but do not supply hunter skill points.
    int pending = dz_hunter_left();
    if (pending == 1 || (pending == 2 && dz_diner_doubled(get_property("trainsetConfiguration"))))
        return get_property("trainsetConfiguration");
    boolean food = pending > 0 || dz_double_food(dz_train_mode(),room,item_amount($item[hunter brain]));
    boolean timber = min(fastenerCount(),lumberCount()) < bridgeGoal();
    string plan = dz_train_layout(food,timber,needOre(),dz_train_allow_ml(),my_level());
    if (pending >= 2) return dz_coal_next(plan,get_property("trainsetPosition").to_int());
    return plan;
}
// Do not let Autoscend's automatic post-bridge workshed swap discard a
// managed train. Honor an explicit request for another workshed.
boolean dz_train_hold_shed() {
    string mode = dz_train_mode();
    if (mode == "stock") return false;
    item want = LX_getDesiredWorkshed();
    if (want != $item[none] && want != $item[model train set]) return false;
    item present = get_workshed();
    return present == $item[model train set] || (mode == "off" && present == $item[none]);
}
void dz_train_route() {
    string mode = dz_train_mode();
    if (mode == "stock") { auto_checkTrainSet(); return; }
    if (!dz_manage_train()) return;
    if (my_level() >= 8 && internalQuestStatus("questL08Trapper") == 0) L8_trapperTalk();
    int pos = get_property("trainsetPosition").to_int();
    if (dz_train_wait(pos,get_property("lastTrainsetConfiguration").to_int()) > 0) return;
    string desired = dz_train_plan();
    if (desired == get_property("trainsetConfiguration")) return;
    if (!dz_train_valid(desired)) abort("[Don Zombie] Invalid train plan. No track changes.");
    dz_guard();
    if (current_round() != 0 || handling_choice() || in_multi_fight() || choice_follows_fight() || fight_follows_choice()) return;
    string key = dz_run_key() + "/" + pos;
    if (get_property("donZ_trainTried") == key) return;
    set_property("donZ_trainTried",key);
    string page = visit_url("campground.php?action=workshed");
    if (!handling_choice() || last_choice() != 1485) {
        if (handling_choice()) abort("[Don Zombie] Unexpected workshed choice. Review in relay.");
        print("[Don Zombie] Train controls not found. Keeping the existing layout.", "red");
        return;
    }
    // Mafia resyncs position, lockout and slots when visiting the workshed.
    if (pos != get_property("trainsetPosition").to_int() || desired != dz_train_plan() ||
        !contains_text(page,"Save Train Set Configuration") ||
        dz_train_wait(get_property("trainsetPosition").to_int(),get_property("lastTrainsetConfiguration").to_int()) > 0 ||
        desired == get_property("trainsetConfiguration")) {
        visit_url("main.php");
        return;
    }
    string [int] pieces = split_string(desired,",");
    int pending = dz_hunter_left();
    auto_modifyTrainSet(dz_train_id(pieces[0]),dz_train_id(pieces[1]),dz_train_id(pieces[2]),dz_train_id(pieces[3]),
        dz_train_id(pieces[4]),dz_train_id(pieces[5]),dz_train_id(pieces[6]),dz_train_id(pieces[7]));
    if (handling_choice() || get_property("trainsetConfiguration") != desired)
        abort("[Don Zombie] Could not verify the train layout. Check the workshed and don_zombie train before resuming.");
    if (pending > 0) set_property("donZ_foodDue",pos+dz_diner_distance(desired,pos));
    print("[Don Zombie] Train layout confirmed | " + desired,"green");
}
void dz_train_status() {
    string mode = dz_train_mode();
    print("Train mode " + mode + " | Diner hunter copies " + dz_diner_total() + " | observed triples " + dz_triples());
    if (my_id().to_int() <= 0 || get_workshed() != $item[model train set]) {
        print("No active model train set detected.");
        return;
    }
    int pos = get_property("trainsetPosition").to_int();
    string layout = get_property("trainsetConfiguration");
    int distance = dz_diner_distance(layout,pos);
    print("Track " + (layout == "" ? "unknown" : layout));
    print("Diner " + (distance == 0 ? "not configured" : "in " + distance + " train advances") +
        " | reconfigure in " + dz_train_wait(pos,get_property("lastTrainsetConfiguration").to_int()) + " advances");
    if (distance > 0 && dz_diner_doubled(layout))
        print(distance == 1 ? "Diner next | coal precedes it." : "Coal Hopper in " + (distance-1) + " train advances | ideal hunter fight.");
    if (dz_hunter_left() > 0) print("Hunter brain pending | ordinary food drops can replace it.");
    if (my_path() == $path[Zombie Slayer] && !in_hardcore() && dz_manage_train())
        print("Preferred layout when available | " + dz_train_plan());
}
void dz_train_config(string value) {
    if (value != "") {
        if (!($strings[auto,brains,stock,off] contains value)) { print("Use don_zombie train [auto|brains|stock|off]. Settings unchanged.","red"); return; }
        if (my_id().to_int() <= 0) { print("Log in to set the train mode.","red"); return; }
        set_property("donZ_trainMode",value);
    }
    dz_train_status();
}

// Reorder existing quest tasks only. Every task still runs its own readiness,
// gear and resource checks. Unknown tasks retain their relative order.
boolean dz_food_free(location loc) {
    monster [int] foes = get_monsters(loc);
    if (count(foes) == 0) return false;
    foreach i, foe in foes {
        foreach it in item_drops(foe)
            if (it.fullness > 0 && !($items[crappy brain,decent brain,good brain,boss brain] contains it)) return false;
    }
    return true;
}
string dz_train_phase() {
    if (!dz_current() || my_path() != $path[Zombie Slayer] || !dz_manage_train()) return "";
    if (auto_haveQueuedForcedNonCombat() || have_effect($effect[Lucky!]) > 0) return "";
    string layout = get_property("trainsetConfiguration");
    int distance = dz_diner_distance(layout,get_property("trainsetPosition").to_int());
    if (distance <= 1) return "";
    if (dz_hunter_left() > 1) return "protect";
    if (!dz_diner_doubled(layout) || !dz_double_food(dz_train_mode(),fullness_limit()-my_fullness(),item_amount($item[hunter brain]))) return "";
    int last = get_property("donZ_hunter").to_int();
    int nextLevel = max(2,last+1);
    if (nextLevel > 15 || my_level() < nextLevel) return "";
    // This is an opportunity, never a claim that a wanderer is guaranteed.
    if (distance == 2) return "coal";
    if (dz_train_mode() == "brains" && last > 0 &&
        my_turncount() >= get_property("donZ_hunterTurn").to_int()+nextLevel) return "wait";
    return "";
}
boolean dz_prefer_task(string task, string phase) {
    if (phase == "") return false;
    if (task == "L3_tavern")
        return phase != "coal" && !$location[The Typical Tavern Cellar].wanderers &&
            dz_food_free($location[The Typical Tavern Cellar]);
    if (phase == "wait") return false;
    switch(task) {
        case "LX_spookyravenManorFirstFloor":
            return internalQuestStatus("questM20Necklace") >= 1 && internalQuestStatus("questM20Necklace") <= 4 &&
                dz_food_free($location[The Haunted Billiards Room]) && dz_food_free($location[The Haunted Library]);
        case "LX_spookyravenManorSecondFloor":
            return internalQuestStatus("questM21Dance") == 1 && dz_food_free($location[The Haunted Bedroom]) &&
                dz_food_free($location[The Haunted Gallery]) && dz_food_free($location[The Haunted Bathroom]);
        case "L4_batCave":
            int bat = internalQuestStatus("questL04Bat");
            return (bat == 0 || bat == 3) && !auto_haveBatWings() && dz_food_free($location[Guano Junction]) &&
                dz_food_free($location[The Boss Bat's Lair]);
        case "L9_chasmBuild":
            return internalQuestStatus("questL09Topping") == 0 &&
                (!canadia_available() || available_amount($item[logging hatchet]) > 0 || $location[Camp Logging Camp].turns_spent > 0) &&
                dz_food_free($location[The Smut Orc Logging Camp]);
        case "L10_rainOnThePlains":
            return internalQuestStatus("questL10Garbage") == 7 && dz_food_free($location[The Castle in the Clouds in the Sky (Basement)]);
    }
    return false;
}
string [int,string] dz_train_tasks(string [int,string] tasks, string phase) {
    if (phase == "") return tasks;
    // Keep setup, free fights, urgent counters and forced events ahead of
    // ordinary quests. Never create a new task or retry a skipped one.
    string [int,string] ordered;
    string [int,string] later;
    boolean quests = false;
    foreach i,task,condition in tasks {
        if (!quests || dz_prefer_task(task,phase)) ordered[count(ordered),task] = condition;
        else later[i,task] = condition;
        if (task == "auto_earlyRoutingHandling") quests = true;
    }
    foreach i,task,condition in later ordered[count(ordered),task] = condition;
    return ordered;
}
""",
'dz_war.ash': r"""// Sidequest ownership is permanent for the war. Only the selected side's
// victories count toward kills per fight, but either side closes the quest.
boolean dz_war_unclaimed(string quest) {
    return get_property("sidequest" + quest + "Completed") == "none";
}
location dz_field(string side) {
    if (side == "fratboy") return $location[The Battlefield (Frat Uniform)];
    if (side == "hippy") return $location[The Battlefield (Hippy Uniform)];
    return $location[none];
}
string dz_war_missing(string uniform) {
    string missing = "";
    foreach i,part in outfit_pieces(uniform)
        if (item_amount(part) + equipped_amount(part) + closet_amount(part) == 0)
            missing += (missing == "" ? "" : ", ") + part;
    return missing;
}
item dz_war_flyer(string side) {
    return side == "fratboy" ? $item[rock band flyers] : $item[jam band flyers];
}
void dz_war_status() {
    int stage = internalQuestStatus("questL12War");
    if (my_path() != $path[Zombie Slayer] || (stage != 0 && stage != 1)) return;
    string side = auto_warSide();
    string uniform = dz_field_uniform(dz_field(side));
    string missing = dz_war_missing(uniform);
    print("[Don Zombie] " + (stage == 0 ? "Before war" : "War gear") + " | " + uniform +
        (missing == "" ? " available" : " | missing " + missing));
    if (stage == 0) return;
    item flyers = dz_war_flyer(side);
    print("[Don Zombie] Island war | " + side + " | defeated " + (1000-auto_warEnemiesRemaining()) +
        "/1000 | sidequests " + auto_warSideQuestsDone() + "/6 | Arena " + get_property("sidequestArenaCompleted") +
        " | " + flyers + " " + item_amount(flyers) + " | flyer ML " + get_property("flyeredML").to_int() +
        "/10000" + (get_property("auto_ignoreFlyer").to_boolean() ? " (ignored)" : ""));
    string credit = "";
    foreach q in $strings[Junkyard,Lighthouse,Orchard,Nuns,Farm]
        credit += q + " " + get_property("sidequest" + q + "Completed") + " | ";
    print("[Don Zombie] " + credit + "kills per battle " + auto_warKillsPerBattle());
}
// Autoscend numbers WarPlan bits in unlock order for each uniform. The first
// three quests are always accessible. Preserve every other reachable wait.
int dz_war_waits(int defeated, int planned, int completed) {
    if (defeated < 0 || defeated >= 1000) return 0;
    int reached = defeated < 64 ? 7 : (defeated < 192 ? 15 : (defeated < 458 ? 31 : 63));
    return planned & reached & (~completed);
}
boolean dz_arena_only(string side, int defeated, int planned, int completed) {
    if (dz_field(side) == $location[none]) return false;
    return dz_war_waits(defeated,planned,completed) == (side == "fratboy" ? 1 : 32);
}
// Counters last only for this script invocation. New flyer credit reopens
// the option, including credit gained while doing unlocked sidequests.
int dz_flyer_score = -1;
int dz_flyer_misses = 0;
int dz_field_remaining = -1;
int dz_field_misses = 0;
boolean dz_flyer_try(int score, boolean stocked, int misses) {
    return stocked && score >= 0 && score < 10000 && misses < 2;
}
// Both the normal war task and the flyer fallback use the same checked
// encounter. KoLmafia owns the casualty counters, including wanderers.
boolean dz_field_step() {
    dz_guard();
    dz_resume_idle();
    int remaining = auto_warEnemiesRemaining();
    if (internalQuestStatus("questL12War") != 1 || get_property("warProgress") == "finished" ||
        remaining < 1 || remaining > 1000 || get_property("_auto_doneToday").to_boolean() ||
        !auto_unreservedAdvRemaining() || my_inebriety() > inebriety_limit()) return false;
    if (remaining != dz_field_remaining) dz_field_misses = 0;
    dz_field_remaining = remaining;
    if (dz_field_misses >= 3)
        abort("[Don Zombie] No verified battlefield progress in three attempts. Check the island map and uniform in relay.");
    location field = dz_field(auto_warSide());
    string uniform = dz_field_uniform(field);
    if (uniform == "" || !is_wearing_outfit(uniform))
        abort("[Don Zombie] Cannot confirm " + uniform + ". Check don_zombie status before resuming.");
    if (!autoAdv(1,field)) abort("[Don Zombie] Battlefield adventure failed. Check the island map and uniform in relay.");
    dz_resume_idle();
    if (auto_warEnemiesRemaining() >= remaining) dz_field_misses++;
    else dz_field_misses = 0;
    return true;
}
// Run only after all ordinary tasks have declined.
boolean dz_war_recover() {
    if (!dz_current() || my_path() != $path[Zombie Slayer] || my_level() < 13 ||
        internalQuestStatus("questL12War") != 1 || get_property("warProgress") == "finished" ||
        get_property("_auto_doneToday").to_boolean() || !auto_unreservedAdvRemaining() ||
        my_inebriety() > inebriety_limit()) return false;
    dz_guard();
    dz_resume_idle();
    string side = auto_warSide();
    int remaining = auto_warEnemiesRemaining();
    int score = get_property("flyeredML").to_int();
    if (get_property("auto_ignoreFlyer").to_boolean() || !dz_war_unclaimed("Arena") ||
        score >= 10000 || !dz_arena_only(side,1000-remaining,bitmask_from_warplan(auto_bestWarPlan()),
            bitmask_from_warplan(auto_warSideQuestsState()))) {
        dz_war_status();
        abort("[Don Zombie] War still active with no eligible task. Check the island and quest log before resuming.");
    }
    if (score != dz_flyer_score) dz_flyer_misses = 0;
    dz_flyer_score = score;
    if (dz_flyer_try(score,item_amount(dz_war_flyer(side)) > 0,dz_flyer_misses)) {
        print("[Don Zombie] Arena is holding up the battlefield. Checking free fights and the turn cost of flyering (" + score + "/10000).", "blue");
        int turns = my_turncount();
        int adv = my_adventures();
        // This helper tries free fights first, then compares the cost of a
        // scaling zone against the battlefield turns saved by the Arena.
        boolean acted = L12_lastDitchFlyer();
        dz_resume_idle();
        int after = get_property("flyeredML").to_int();
        if (acted || turns != my_turncount() || adv != my_adventures() || score != after) {
            if (after <= score) dz_flyer_misses++;
            else dz_flyer_misses = 0;
            print("[Don Zombie] Arena flyer ML " + score + " -> " + after + "/10000");
            return true;
        }
    }
    // Don't change auto_ignoreFlyer. Later orchard or nuns fights can still
    // earn credit. Return to normal routing after one battlefield encounter.
    dz_guard();
    if (!auto_unreservedAdvRemaining() || get_property("_auto_doneToday").to_boolean()) return false;
    print("[Don Zombie] No useful flyer fight. Continuing on " + dz_field(side) + " | " + remaining + " enemies left.", "blue");
    equipWarOutfit();
    return dz_field_step();
}
""",
'dz_watch.ash': r"""// Local fight observer, installed only for the duration of this run.
import <donz/dz_core.ash>
import <donz/dz_diner.ash>
void main(string event, string meta, string page) {
    if (event != "COMBAT_ROUND" || !dz_current() || my_path() != $path[Zombie Slayer]) return;
    int id = last_monster().id;
    if (contains_text(meta, "Deputy Nick Soames")) id = 1220;
    dz_diner_observe(id,page);
    int lvl = dz_hunter_level(id);
    if (lvl == 0) return;
    boolean won = contains_text(page,"<!--WINWINWIN-->");
    if (won && lvl > get_property("donZ_hunter").to_int()) {
        set_property("donZ_hunter",lvl);
        set_property("donZ_hunterTurn",my_turncount());
        print("[Don Zombie] Hunter " + lvl + " defeated at turn " + my_turncount() + ".", "blue");
    }
    if (dz_done(dz_state())) return;
    if (id == 1220) {
        if (get_property("donZ_clan").to_int() != get_clan_id()) {
            dz_record("unverified");
            return;
        }
        dz_record(dz_next(dz_state(),page));
    } else if (lvl > 8) dz_record("unverified");
}
""",
}
HEADER = """// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
"""

def once(body, old, new):
    if body.count(old)!=1:
        raise ValueError('Unexpected Autoscend version. Missing or ambiguous anchor '+repr(old[:80]))
    return body.replace(old,new,1)

def span(body, start, end, new):
    if body.count(start)!=1:
        raise ValueError('Unexpected Autoscend section '+start)
    i=body.index(start)
    j=body.index(end,i+len(start))
    return body[:i]+new+body[j:]

def build(s):
    def read(p):
        return (s/p).read_text(encoding='utf-8-sig')
    main=read('autoscend.ash')
    for dependency in ['c2t_megg.ash','c2t_apron.ash','autoscend/autoscend_header.ash']:
        if not (s/dependency).is_file():
            raise ValueError('Missing '+dependency+'. Install Autoscend and its dependencies via the gCLI.')
    output={'donz/'+name:body for name,body in SRC.items() if name.endswith('.ash')}
    main=once(main,'import <autoscend/autoscend_header.ash>', '''import <autoscend/autoscend_header.ash>
import <donz/dz_core.ash>
import <donz/dz_ml.ash>
import <donz/dz_heartstone.ash>
import <donz/dz_diner.ash>
import <donz/dz_train.ash>
import <donz/dz_bells.ash>
import <donz/dz_cod.ash>
import <donz/dz_petasus.ash>
import <donz/dz_finish.ash>
import <donz/dz_rift.ash>
import <donz/dz_tools.ash>
import <donz/dz_candy.ash>
import <donz/dz_war.ash>
import <donz/dz_palindome.ash>
import <donz/dz_progress.ash>
import <donz/dz_slope.ash>
import <donz/dz_prep.ash>
import <donz/dz_tests.ash>''')
    def replace_module(path,name,body):
        nonlocal main
        new='donz/dz_'+name+'.ash'
        main=once(main,'import <'+path+'>','import <'+new+'>')
        output[new]=body
    # Isolate both candy callers (free-fight bookkeeping and candy acquisition).
    p='autoscend/quests/level_any.ash'
    quests=span(read(p),'int freeCandyFightsLeft()', 'string candyBlockOutfit(string type)', '''int freeCandyFightsLeft() { return dz_candy_left(); }
boolean candyBlock() { return dz_candy_block(); }

''')
    quests=once(quests,'boolean LX_setWorkshed(){','boolean dz_reported_empty_shed = false;\nboolean LX_setWorkshed(){')
    quests=once(quests,'auto_log_warning("Unable to find workshed to install");','''if (!dz_reported_empty_shed) {
                auto_log_info("No usable workshed item found. Continuing without one.");
                dz_reported_empty_shed = true;
            }''')
    replace_module(p,'any','\n'.join((line[1:] if line.startswith(' \t') else line).rstrip() for line in quests.splitlines()).rstrip()+'\n')
    p='autoscend/auto_equipment.ash'
    equipment=read(p)
    # Apply the Codpiece bonus and protect the list in both normal and stat-gain passes.
    equipment="""string dz_gear_max(string req) {
    return dz_list_goals(dz_cod_max(req),dz_locked_offhand != $item[none]);
}

"""+equipment
    at="// We could have added LED Candle to maximizer earlier when Jill was our familiar, but it's been replaced."
    equipment=once(equipment,at,'set_property("auto_maximize_current",dz_gear_max(get_property("auto_maximize_current")));\n\t'+at)
    for term in ['statement,0,0,true,true','maximizerStatement,true','to_max, false']:
        arg, args = term.split(',',1)
        equipment=once(equipment,'maximize('+term+')','maximize(dz_gear_max('+arg+'),'+args+')')
    # The horde is represented by my_mp(), but MP regeneration doesn't restore it.
    equipment=once(equipment,'if(in_darkGyffte())\n\t{\n\t\tres += ",0.8hp,4hp regen";',
        'if(in_darkGyffte() || in_zombieSlayer())\n\t{\n\t\tres += ",0.8hp,4hp regen";')
    # Apply adventuring gear preferences without making them a global
    # maximizer goal. Only the final pass carries its request into post_adv.
    equipment=once(equipment,'void equipMaximizedGear()\n{\n\tfinalizeMaximize();',"""void dz_equip_outfit()
{""")
    equipment=once(equipment,'void equipOverrides()',"""void equipMaximizedGear()
{
    finalizeMaximize();
    dz_equip_outfit();
}

void dz_equip_adventure(boolean buffing)
{
    finalizeMaximize();
    string req = get_property("auto_maximize_current");
    string goal = dz_prefer_petasus(req);
    if (goal != req) set_property("auto_maximize_current",goal);
    try {
        dz_equip_outfit();
    } finally {
        if (buffing && goal != req) set_property("auto_maximize_current",req);
    }
}

void equipOverrides()""")
    replace_module(p,'equipment',equipment)
    p='autoscend/auto_util.ash'
    util=read(p)
    # Direct autoMaximize calls (tower tests and A-Boo Peak) bypass finalizeMaximize.
    for params in ['boolean simulate','int maxPrice, int priceLevel, boolean simulate','int maxPrice, int priceLevel, boolean simulate, boolean includeEquip']:
        at='autoMaximize(string req, '+params+')\n{'
        util=once(util,at,at+'\n\treq = dz_cod_max(req);')
    util=once(util,'print("[DEBUG] " + s, color);','print("[DEBUG] " + s, to_lower_case(color) == "red" ? "blue" : color);')
    # Count usable LUCK before spending a clover pull or visiting the Hermit.
    util=once(util,'numClovers += available_amount($item[11-Leaf Clover]);',"""numClovers += available_amount($item[11-Leaf Clover]);
		if (have_effect($effect[Lucky!]) > 0 || dz_heart_use($effect[Lucky!],true)) numClovers++;""")
    util=once(util,'\t\t//heartstone\n\t\tnumClovers += auto_heartstoneLuckRemaining();\n','')
    util=span(util,'\tif (auto_heartstoneLuckRemaining() > 0)','\tif (auto_AprilSaxLuckyLeft() > 0)',"""	if (dz_heart_use($effect[Lucky!],false))
	{
		auto_log_info("Clover usage initialized, using Heartstone LUCK.");
		set_property("auto_luckySource",to_string($item[Heartstone]));
		return true;
	}

""")
    replace_module(p,'util',util)
    p='autoscend/combat/auto_combat.ash'
    combat=read(p)
    at='string auto_combatHandler(int round, monster enemy, string text)\n{'
    combat=once(combat,at,at+'''
    if (auto_isShadowRiftMonster(enemy))
        abort("[Don Zombie] Unexpected Rift enemy " + enemy + ". Finish in relay. No automatic Bilious Burst.");''')
    at='set_property("auto_diag_round", round);'
    combat=once(combat,at,at+'\n'+SRC['dz_combat.inc'])
    at='\tretval = auto_combatDefaultStage5(round, enemy, text);'
    combat=once(combat,at,SRC['dz_kill.inc'].rstrip())
    replace_module(p,'combat',combat)
    # Free fights such as the scientist's tentacle call pre_adv by name.
    p='autoscend/auto_adventure.ash'
    adventure=once(read(p),'cli_execute("auto_pre_adv");',
        'if (!cli_execute("call donz/dz_pre.ash")) abort("[Don Zombie] Preparation failed before " + loc + ".");')
    at = 'if (!cli_execute("call donz/dz_pre.ash")) abort("[Don Zombie] Preparation failed before " + loc + ".");'
    adventure=once(adventure,at,at+"""
    if (count(url) > 0 && contains_text(url[0],"action=pal_drlabel") &&
        (!have_equipped($item[486]) || !have_equipped($item[Mega Gem])))
        abort("[Don Zombie] Dr. Awkward needs both the Talisman and the Mega Gem. Check your accessory overrides.");""")
    replace_module(p,'adventure','\n'.join(line.rstrip() for line in adventure.splitlines()).rstrip()+'\n')
    # The stock dispatcher checks have_skill before equipping conditional skill gear.
    # Route Bloodbathed through this companion.
    p='autoscend/auto_buff.ash'
    buff=read(p)
    start='case $effect[Bloodbathed]:'
    end='case $effect[Bloodstain-Resistant]:'
    if 'auto_wantToBCZ($skill[BCZ: Blood Bath])' not in buff[buff.index(start):buff.index(end)]:
        raise ValueError('Unexpected Autoscend Bloodbathed provider')
    buff=span(buff,start,end,start+'\n        return dz_bath_try(speculative);\n    ')
    # The stock Shadow Waters provider bypasses the usual adventure handling.
    buff=span(buff,'case $effect[Shadow Waters]:','case $effect[Shells of the Damned]:',
        'case $effect[Shadow Waters]:\n\t\treturn false; // Do not use a lodestone or change the Rift entrance.\n\t')
    for name in ['Best Pals','Ultraheart']:
        start='case $effect['+name+']:'
        buff=span(buff,start,'\n',start+' return dz_heart_use(buff,speculative);')
    replace_module(p,'buff',buff)
    p='autoscend/auto_acquire.ash'
    acq=read(p)
    acq=span(acq,'\tif(day == 1)\n\t{\n\t\tset_property("lightsOutAutomation", "1");','\t// do this regardless of day',SRC['dz_opener.inc']+'\n')
    # During Ronin, use on-hand storage for item pulls. Leave the standard crafting,
    # consumption, NPC and other Autoscend logic in place.
    acq=once(acq,'boolean canPull(item it, boolean historical)\n{','''boolean canPull(item it, boolean historical)
{
    if (!can_interact() && storage_amount(it) < 1) return false;''')
    acq=once(acq,'boolean pullXWhenHaveY(item it, int howMany, int whenHave)\n{','''boolean pullXWhenHaveY(item it, int howMany, int whenHave)
{
    if (!can_interact() && storage_amount(it) < howMany) return false;''')
    replace_module(p,'acquire',acq)
    p='autoscend/paths/zombie_slayer.ash'
    path=span(read(p),'\tbuffer page = visit_url("campground.php?action=grave");','\n}',SRC['dz_skills.inc'])
    if path.count('return my_hp() >= target;') == 2:
        path=path.replace('return my_hp() >= target;','return my_mp() >= target;')
    # A refused meal (e.g. auto_limitConsume) must not spin the main loop.
    path=once(path,'autoEat(min(item_amount($item[hunter brain]), fullness_limit() - my_fullness()), $item[hunter brain]);',
        "int before = item_amount($item[hunter brain]);\n        if (!autoEat(min(before, fullness_limit() - my_fullness()), $item[hunter brain]) || item_amount($item[hunter brain]) >= before) break;")
    replace_module(p,'path',path)
    # A sidequest already claimed by the enemy cannot be earned again.
    # Keep Autoscend's real completion counts and cost model. Exclude closed
    # quests before it scores any candidates, not just at battlefield entry.
    p='autoscend/quests/level_12.ash'
    war=read(p)
    for quest in ('Arena','Junkyard','Lighthouse','Orchard','Nuns','Farm'):
        war=once(war,'boolean consider'+quest+' = true;',
                 'boolean consider'+quest+' = dz_war_unclaimed("'+quest+'");')
    war=once(war,'int advCostFarm = auto_estimatedAdventuresForDooks();',
             'int advCostFarm = considerFarm ? auto_estimatedAdventuresForDooks() : 0;')
    war=once(war,'boolean L12_flyerFinish()\n{','boolean L12_flyerFinish()\n{\n\tif (!dz_war_unclaimed("Arena")) return false;')
    war=once(war,'if(get_property("sidequestFarmCompleted") != "none")\n\t{\n\t\tset_property("auto_skipL12Farm", "true");',
             'if(!dz_war_unclaimed("Farm"))\n\t{')
    # Do not manufacture an extra casualty when an adventure fails.
    war=span(war,'\t\tif(!autoAdv(1, $location[The Battlefield (Frat Uniform)]))',
             'boolean L12_getOutfit()', '\t}\n\treturn dz_field_step();\n}\n\n')
    def clean_module(body):
        return '\n'.join(line.rstrip() for line in body.splitlines()).rstrip()+'\n'
    replace_module(p,'island',clean_module(war))
    # A ski outfit without its left pole cannot earn Extremity. Patch the
    # quest itself so early routing and the ordinary task use the same plan.
    p='autoscend/quests/level_08.ash'
    trapper=span(read(p),'\t// First choice is the MtLargeHuge IOTM equipment',
                 "\t// We don't need to force the first NC",SRC['dz_outfit.inc'])
    trapper=once(trapper,'if (auto_haveMcHugeLargeSkis())\n\t\t{\n\t\t\tequip($slot[back]',
        'if (auto_haveMcHugeLargeSkis() && !(dz_slope_list() && possessOutfit("eXtreme Cold-Weather Gear",true)))\n\t\t{\n\t\t\tequip($slot[back]')
    replace_module(p,'trapper',clean_module(trapper))
    # This task runs before L12_islandWar and otherwise keeps asking for
    # new flyers if the opposing camp already owns the Arena.
    p='autoscend/auto_routing.ash'
    routing=read(p)
    for side in ('fratboy','hippy'):
        routing=once(routing,'get_property("sidequestArenaCompleted")!="'+side+'"','dz_war_unclaimed("Arena")')
    replace_module(p,'routing',clean_module(routing))
    p='autoscend/quests/level_13.ash'
    tower=read(p)
    # Limit the inherited Wall of Bones lantern search to the two wood items.
    tower=once(tower,'foreach lantern in $items[congressional medal of insanity, petrified wood water purifier,',
                     'foreach lantern in $items[petrified wood water purifier,')
    tower=span(tower,'\t\tlanterns *= have_equipped($item[congressional medal of insanity])','\t\treturn MLDamageToMonsterMultiplier()', '')
    at='if(get_property("auto_stayInRun").to_boolean())'
    tower=once(tower,at,'''if (in_zombieSlayer()) {
        if (get_property("questL13Final") != "step13")
            abort("[Don Zombie] Could not confirm prism readiness. Check the tower in relay.");
        dz_finish(get_property("donZ_goal"));
        abort("[Don Zombie] Run complete. No new ascension started.");
    }
    '''+at)
    replace_module(p,'tower',tower)
    pre=read('autoscend/auto_pre_adv.ash')
    pre=once(pre,'import<autoscend.ash>','import <don_zombie.ash>')
    pre=once(pre,'\tauto_log_debug("Low max MP detected.", "red");\n','')
    pre=once(pre,'addToMaximize("-1000mana cost, -tie");\n\tequipMaximizedGear();',
             'addToMaximize("-tie");\n\tdz_equip_adventure(true);')
    pre=once(pre,'\tremoveFromMaximize("-1000mana cost");\n\n','')
    pre=once(pre,'//save some MP while buffing\n\titem[int] beforeBuffs = auto_saveEquipped();',
             '// Prepare the outfit before applying buffs.')
    pre=once(pre,'\tequipMaximizedGear();','\tdz_equip_adventure(false);')
    pre=once(pre,'preAdvUpdateFamiliar(place);','preAdvUpdateFamiliar(place);\n\tdz_heart_use($effect[none],false);')
    at='// Act on ML settings'
    pre=once(pre,at,"""boolean questML = highMLZones contains place;
    boolean defensiveML = doML && dz_defensive_ml(place,questML);
    if (defensiveML)
    {
        // Reduce controllable ML without spending a remover on Bloodbathed.
        doML = false;
        auto_change_mcd(0);
        addToMaximize(get_property("auto_MLSafetyLimit") == "-1" ? "-1000ml" : "-10ml");
        if (place == $location[The eXtreme Slope]) addToMaximize("2mox,1hp");
        auto_log_debug("Backing off routine ML at " + place + " with " + my_hp() +
            " HP, " + my_mp() + " minions and " + have_effect($effect[Bloodbathed]) + " turns of Bloodbathed.");
    }

    """+at)
    pre=once(pre,'if(lowMLZones contains place)\n\t{\n\t\tauto_log_debug(',
                 'if(defensiveML || lowMLZones contains place)\n\t{\n\t\tauto_log_debug(')
    at='auto_MaxMLToCap(auto_convertDesiredML(150), false);'
    pre=once(pre,at,'''// A long XP buff can outlast this zone.
        dz_bath_skip = dz_hold_bath(place,questML,
            forcedNonCombat || (combatModifier._boolean && combatModifier._int < 0));
        try {
            auto_MaxMLToCap(auto_convertDesiredML(150), false);
        } finally {
            dz_bath_skip = false;
        }''')
    pre=once(pre,'auto_ghost_prep(place);','''auto_ghost_prep(place);
    boolean heating = place == $location[The Haunted Boiler Room] && equipped_item($slot[off-hand]) == $item[unstable fulminate];
    if (dz_window(my_level(),place.wanderers,dz_state())) {
        if (heating)
            abort("[Don Zombie] Boiler gear conflicts with the supply list. If you already donated this run, use don_zombie pistol donated. Otherwise resolve the deputy in another wandering zone.");
        if (!autoForceEquip($slot[off-hand],$item[photo booth supply list]) || !dz_armed())
            abort("[Don Zombie] Could not lock the supply list. No next adventure.");
        dz_locked_offhand = $item[photo booth supply list];
    } else if (heating) dz_locked_offhand = $item[unstable fulminate];
    if (dz_locked_offhand != $item[none]) {
        // Stock auto_post_adv rebuilds +equip terms from the per-adventure
        // queue in a separate interpreter. Retire only the conflicting requests.
        foreach hand in $slots[off-hand,weapon] {
            string pref = getMaximizeSlotPref(hand);
            if (get_property(pref) != "" && dz_list_conflict(hand,getTentativeMaximizeEquip(hand)))
                set_property(pref,"");
        }
    }''')
    pre=once(pre,'ret = auto_pre_adventure();','''dz_guard();
        if (dz_is_rift(my_location())) abort("[Don Zombie] Skipping unexpected Shadow Rift entry. Check relay.");
        ret = auto_pre_adventure();
        // Catch even a bypass, late gear change or a level gained during preparation.
        if (ret) {
            dz_check_gear(my_location());
            dz_check_slope(my_location());
        }''')
    pre=once(pre,'if (!ret)\n\t\t{','dz_locked_offhand = $item[none];\n\t\tif (!ret)\n\t\t{')
    pre=once(pre,'auto_ghost_prep(place);','''auto_ghost_prep(place);
    if (place == $location[The Haunted Billiards Room] && dz_cod_in_run() && auto_isInEternityCodpiece($item[giant pearl]))
        addToMaximize("250pool skill");''')
    output['donz/dz_pre.ash']=pre
    main=once(main,'scripts/autoscend/auto_pre_adv.ash','scripts/donz/dz_pre.ash')
    main=span(main,'if (!get_property("auto_disableExcavator").to_boolean())','backupSetting("hpAutoRecovery",', '''backupSetting("spadingScript", "donz/dz_watch.ash");
    ''')
    # An active Rufus quest bypasses the stock daily check and can monopolize doTasks.
    phone = [line for line in main.splitlines() if 'auto_doPhoneQuest(' in line]
    if len(phone) != 1 or ''.join(phone[0].split()) != 'if(auto_doPhoneQuest())returntrue;':
        raise ValueError('Unexpected Autoscend Rufus routing')
    main=once(main,phone[0],'\t// Optional Rufus quests must never preempt the ascension route.')
    main=once(main,'auto_checkTrainSet();','dz_train_route();')
    main=once(main,'foreach i,task_function,condition_function in task_order[task_path]',
        'boolean dz_checked_war = false;\n\tstring [int,string] tasks = dz_train_tasks(task_order[task_path],dz_train_phase());\n\tforeach i,task_function,condition_function in tasks')
    main=once(main,'boolean result = call boolean task_function();',
        'if (task_function == "LX_setWorkshed" && dz_train_hold_shed()) continue;\n            if (task_function == "L12_islandWar") dz_checked_war = true;\n            if (task_function == "L11_shenStartQuest") dz_check_diary();\n            if (task_function == "L11_palindome") {\n                if (dz_palindome()) return true;\n                continue;\n            }\n            boolean result = call boolean task_function();')
    # Only recover if every normal task declined. Keep upstream task data intact.
    at='return false;\n}\n\nboolean doTasks()'
    main=once(main,at,at.replace('return false;', 'return dz_checked_war && dz_war_recover();'))
    main=once(main,'''auto_log_warning("Had overdue sausage but couldn't find a zone to burn delay", "red");''',
        'auto_log_debug("Skipping the optional Kramco Sausage Goblin fight. No quest zone needs delay.");')
    main=once(main,'auto_log_info("I should not get here more than once because I pretty much just finished all my in-run stuff. Beep", "blue");\n\treturn false;',
        'return dz_no_task();')
    main=span(main,'\t// the main loop of autoscend is doTasks()', '\n}\n\nvoid print_help_text()', SRC['dz_loop.inc'].rstrip())
    main=once(main,'auto_getClanPhotoBoothDefaultItems();','// Our picks were made before day initialization.')
    main=once(main,'auto_getClanPhotoBoothEffect("space",3);','// Leave other clans alone.')
    main=once(main,'while(zataraClanmate());','// Skip the optional clan-hopping fortune consult.')
    main=once(main,'initializeDay(my_daycount());','''dz_guard();
    dz_booth();
    dz_bells_setup();
    initializeDay(my_daycount());''')
    main=once(main,'boolean doTasks()\n{','''boolean doTasks()
{
    dz_guard();''')
    main=once(main,'void main(string... input)','void dz_unused_upstream_entry(string... input)')
    main=main[:main.index('void dz_unused_upstream_entry(')] + SRC['dz_main.inc']
    output['don_zombie.ash']=main
    return {p:HEADER+t for p,t in output.items()}

def install(s,root,check):
    files=build(s)
    todo=[]
    for rel,body in files.items():
        path=root/rel
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError('Refusing to replace a symlink: '+str(path))
        if path.exists():
            old=path.read_text(encoding='utf-8')
            if old==body: continue
            if not old.startswith(('// Don Zombie 1.0 | generated companion','// Don Zombie 1.1 | generated companion','// Don Zombie 1.2 | generated companion','// Don Zombie 1.3 | generated companion','// Don Zombie 1.4 | generated companion')):
                raise ValueError('Unrecognized file, left untouched: '+str(path))
        todo.append((path,body))
    if check:
        print('Autoscend layout OK. Would write',len(todo),'companion files in',root)
        return
    for path,body in todo:
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=path.parent,delete=False) as fp:
            fp.write(body)
        os.chmod(fp.name,0o644)
        os.replace(fp.name,path)
    # Leave local edits and symlinks alone during upgrades from older releases.
    retired = root/'donz/dz_medal.ash'
    if not retired.is_symlink() and retired.is_file():
        digest = hashlib.sha256(retired.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
        if digest == '861e13c424213415db13cc459d752f9882b2bc1958ccb30eed8ec5ed8ba4fb66':
            retired.unlink()
    print('Don Zombie ready in',root,'|',len(todo),'files written. Original Autoscend files unchanged.')
    print('gCLI   don_zombie test   then   don_zombie status')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scripts',type=Path,help='KoLmafia scripts directory containing autoscend.ash')
    p.add_argument('--check',action='store_true',help='Validate compatibility without writing')
    p.add_argument('--output',type=Path,help='Stage the extension separately')
    a=p.parse_args()
    h=Path.home()
    if a.scripts: s=a.scripts.expanduser().resolve()
    else:
        candidates=[Path.cwd()/'scripts',Path.cwd()/'data/scripts',h/'.kolmafia/scripts']
        matches={x.resolve() for x in candidates if (x/'autoscend.ash').is_file()}
        if len(matches)!=1: raise ValueError('Pass --scripts /path/to/KoLmafia/scripts. Found '+str(len(matches))+' matching installations.')
        s=matches.pop()
    install(s,a.output.expanduser().resolve() if a.output else s,a.check)

if __name__=='__main__':
    try: main()
    except (OSError,ValueError) as e:
        sys.exit('Stopped. '+str(e))
