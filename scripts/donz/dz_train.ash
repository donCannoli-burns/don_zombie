// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Use the actual train counter, including free fights. trainsetPosition % 8 is the next slot.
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
        auto_log_warning("Train controls not found. Keeping the existing layout.", "red");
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
    auto_log_info("Train layout confirmed | " + desired,"green");
}
void dz_train_status() {
    string mode = dz_train_mode();
    auto_log_info("Train mode " + mode + " | Diner hunter copies " + dz_diner_total() + " | observed triples " + dz_triples());
    if (my_id().to_int() <= 0 || get_workshed() != $item[model train set]) {
        auto_log_info("No active model train set detected.");
        return;
    }
    int pos = get_property("trainsetPosition").to_int();
    string layout = get_property("trainsetConfiguration");
    int distance = dz_diner_distance(layout,pos);
    auto_log_info("Track " + (layout == "" ? "unknown" : layout));
    auto_log_info("Diner " + (distance == 0 ? "not configured" : "in " + distance + " train advances") +
        " | reconfigure in " + dz_train_wait(pos,get_property("lastTrainsetConfiguration").to_int()) + " advances");
    if (distance > 0 && dz_diner_doubled(layout))
        auto_log_info(distance == 1 ? "Diner next | coal precedes it." : "Coal Hopper in " + (distance-1) + " train advances | ideal hunter fight.");
    if (dz_hunter_left() > 0) auto_log_warning("Hunter brain pending | ordinary food drops can replace it.");
    if (my_path() == $path[Zombie Slayer] && !in_hardcore() && dz_manage_train())
        auto_log_info("Preferred layout when available | " + dz_train_plan());
}
void dz_train_config(string value) {
    if (value != "") {
        if (!($strings[auto,brains,stock,off] contains value)) { auto_log_error("Use don_zombie train [auto|brains|stock|off]. Settings unchanged."); return; }
        if (my_id().to_int() <= 0) { auto_log_error("Log in to set the train mode."); return; }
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
