// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Zombie Slayer's task list can finish with the Arena still blocking the war.
// Run only after the regular quest, softblock and leveling tasks all declined.
item dz_war_flyer(string side) {
    return side == "fratboy" ? $item[rock band flyers] : $item[jam band flyers];
}
void dz_war_status() {
    if (my_path() != $path[Zombie Slayer] || internalQuestStatus("questL12War") != 1) return;
    string side = auto_warSide();
    item flyers = dz_war_flyer(side);
    print("[Don Zombie] Island war | " + side + " | defeated " + (1000-auto_warEnemiesRemaining()) +
        "/1000 | sidequests " + auto_warSideQuestsDone() + "/6 | Arena " + get_property("sidequestArenaCompleted") +
        " | " + flyers + " " + item_amount(flyers) + " | flyer ML " + get_property("flyeredML").to_int() +
        "/10000" + (get_property("auto_ignoreFlyer").to_boolean() ? " (ignored)" : ""));
}
// Autoscend numbers WarPlan bits in unlock order for each uniform. The first
// three quests are always accessible. Preserve every other reachable wait.
boolean dz_arena_only(string side, int defeated, int planned, int completed) {
    if (defeated < 0 || defeated >= 1000 || (side != "fratboy" && side != "hippy")) return false;
    int reached = defeated < 64 ? 7 : (defeated < 192 ? 15 : (defeated < 458 ? 31 : 63));
    int arena = side == "fratboy" ? 1 : 32;
    return (planned & reached & (~completed)) == arena;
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
    if (get_property("auto_ignoreFlyer").to_boolean() || get_property("sidequestArenaCompleted") != "none" ||
        score >= 10000 || !dz_arena_only(side,1000-remaining,bitmask_from_warplan(auto_bestWarPlan()),
            bitmask_from_warplan(auto_warSideQuestsState()))) {
        dz_war_status();
        abort("[Don Zombie] War still active with no eligible task. Check the island and quest log before resuming.");
    }
    if (score != dz_flyer_score) dz_flyer_misses = 0;
    dz_flyer_score = score;
    if (remaining != dz_field_remaining) dz_field_misses = 0;
    dz_field_remaining = remaining;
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
    if (dz_field_misses >= 3)
        abort("[Don Zombie] No verified battlefield progress in three attempts. Check the island map and uniform in relay.");
    location field = side == "fratboy" ? $location[The Battlefield (Frat Uniform)] : $location[The Battlefield (Hippy Uniform)];
    print("[Don Zombie] No useful flyer fight. Continuing on " + field + " | " + remaining + " enemies left.", "blue");
    equipWarOutfit();
    if (!autoAdv(1,field)) abort("[Don Zombie] Battlefield adventure failed. Check the island map and uniform in relay.");
    dz_resume_idle();
    if (auto_warEnemiesRemaining() >= remaining) dz_field_misses++;
    else dz_field_misses = 0;
    return true;
}
