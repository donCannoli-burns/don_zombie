// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Optional adventuring accessory. Never change Autoscend's shared overrides.
boolean dz_medal_on() {
    return get_property("donZ_medalRun") == dz_run_key() && dz_softcore_zombie();
}
boolean dz_medal_ready() {
    item medal = $item[Congressional Medal of Insanity];
    return (have_equipped(medal) || item_amount(medal) > 0) && auto_can_equip(medal);
}
void dz_medal_config(string mode) {
    if (mode == "on") {
        if (!dz_softcore_zombie()) abort("[Don Zombie] Enable the medal during a Softcore Zombie Slayer run.");
        set_property("donZ_medalRun",dz_run_key());
    } else if (mode == "off") remove_property("donZ_medalRun");
    item medal = $item[Congressional Medal of Insanity];
    string state = have_equipped(medal) ? "worn" : item_amount(medal) < 1 ? "not on hand" :
        dz_medal_ready() ? "in inventory" : "cannot equip yet";
    print("[Don Zombie] " + medal + " | " + (dz_medal_on() ? "on for this ascension" : "off") + " | " + state);
}

// Inspect the complete request, including any queued +equip terms. A slot
// exclusion keeps its current item, so it also consumes one accessory slot.
string dz_medal_goal(string req) {
    item medal = $item[Congressional Medal of Insanity];
    int free = 3;
    boolean [string] locked;
    foreach i,part in split_string(req,",") {
        string term = to_lower_case(dz_trim(part));
        if (term == "-acc" || term == "-accessory" || term == "-accessories" ||
            starts_with(term,"+outfit ") || starts_with(term,"outfit ")) return req;
        if ($strings[-acc1,-acc2,-acc3] contains term) {
            if (!locked[term]) free--;
            locked[term] = true;
        }
        matcher equipTerm = create_matcher("^([+-]?)equip\\s+(.+)$",term);
        if (!find(equipTerm)) continue;
        item it = to_item(group(equipTerm,2));
        if (it == medal) return req;
        if (group(equipTerm,1) != "-" && it.to_slot() == $slot[acc1]) free--;
    }
    if (free < 1) return req;
    return req + (req == "" || ends_with(req,",") ? "" : ",") + "+equip " + medal;
}
