// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Don Zombie | Shared state. No adventure or network actions at import.
void auto_log(string s, string color, int log_level)
{
	if(log_level > get_property("auto_log_level").to_int())
	{
		return;
	}
	switch(log_level)
	{
		case 1:
			print("[WARNING] " + s, color);
			break;
		case 2:
			print("[INFO] " + s, color);
			break;
		case 3:
			print("[DEBUG] " + s, to_lower_case(color) == "red" ? "blue" : color);
			break;
	}
}

void auto_log_error(string s)
{
	print("[ERROR] " +s, "red");
}

void auto_log_warning(string s, string color)
{
	auto_log(s, color, 1);
}

void auto_log_warning(string s)
{
	auto_log(s, "orange", 1);
}

void auto_log_info(string s, string color)
{
	auto_log(s, color, 2);
}

void auto_log_info(string s)
{
	auto_log(s, "blue", 2);
}

void auto_log_debug(string s, string color)
{
	auto_log(s, color, 3);
}

void auto_log_debug(string s)
{
	auto_log(s, "black", 3);
}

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
    if (state == "donated") auto_log_info("Sheriff pistol supplies confirmed for clan #" + get_property("donZ_clan") + " (+2%). Quest routing continues.", "green");
    else if (state == "unlocked") auto_log_info("The clan already has enough Sheriff pistol supplies.", "green");
    else if (state == "unverified") auto_log_error("No confirmed pistol contribution. Check the combat log and the booth.");
    else auto_log_info("Pistol status = " + state, "blue");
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
        auto_log_warning("Restoring the supply list after a late gear change at " + where + ".", "blue");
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
    auto_log_info("King freed. Aftercore class = " + goal + ". Stopping here.", "green");
}
