// Don Zombie 1.2 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing and prism controls.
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
int dz_diner_distance(string layout, int pos) {
    string [int] pieces = split_string(layout,",");
    if (pos < 0 || count(pieces) != 8) return 0;
    for i from 0 to 7
        if (pieces[(pos+i)%8] == "trackside_diner") return i+1;
    return 0;
}
boolean dz_double_food(string mode, int room, int premium) {
    return mode == "brains" || (mode == "auto" && room > premium);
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
string dz_train_plan() {
    int room = max(0,fullness_limit() - my_fullness());
    int premium = item_amount($item[hunter brain]) + item_amount($item[boss brain]);
    boolean food = dz_double_food(dz_train_mode(),room,premium);
    boolean timber = min(fastenerCount(),lumberCount()) < bridgeGoal();
    return dz_train_layout(food,timber,needOre(),dz_train_allow_ml(),my_level());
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
    if (mode == "off" || get_workshed() != $item[model train set] || !auto_is_valid($item[model train set])) return;
    if (LX_getDesiredWorkshed() != $item[none] && LX_getDesiredWorkshed() != $item[model train set]) return;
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
    if (!contains_text(page,"Save Train Set Configuration") ||
        dz_train_wait(get_property("trainsetPosition").to_int(),get_property("lastTrainsetConfiguration").to_int()) > 0 ||
        desired == get_property("trainsetConfiguration")) {
        visit_url("main.php");
        return;
    }
    string [int] pieces = split_string(desired,",");
    auto_modifyTrainSet(dz_train_id(pieces[0]),dz_train_id(pieces[1]),dz_train_id(pieces[2]),dz_train_id(pieces[3]),
        dz_train_id(pieces[4]),dz_train_id(pieces[5]),dz_train_id(pieces[6]),dz_train_id(pieces[7]));
    if (handling_choice() || get_property("trainsetConfiguration") != desired)
        abort("[Don Zombie] Could not verify the train layout. Check the workshed and don_zombie train before resuming.");
    print("[Don Zombie] Train layout confirmed | " + desired,"green");
}
void dz_train_status() {
    string mode = dz_train_mode();
    print("Train mode " + mode + " | confirmed Diner brain copies this run " + dz_diner_total() + dz_diner_summary());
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
    if (my_path() == $path[Zombie Slayer] && !in_hardcore() && (mode == "auto" || mode == "brains"))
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
