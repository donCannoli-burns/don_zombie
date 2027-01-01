// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// The left pole and supply list need the same hand. Pick a route before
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
