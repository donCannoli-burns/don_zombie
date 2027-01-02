// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// The main quest stays at step2 from the diary through the Council hand-in.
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
