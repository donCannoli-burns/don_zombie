// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Sidequest ownership is permanent for the war. Only the selected side's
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
