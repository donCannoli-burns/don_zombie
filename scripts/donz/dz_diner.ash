// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Only hunter brains count as Diner food in Zombie Slayer. The Diner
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
