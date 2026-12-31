// Don Zombie 1.2 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing and prism controls.
// Parse only the first reward belonging to the Diner. A monster can drop
// its own brain later on the same page, even if the train gave toast.
record dz_diner_reward {
    string kind;
    int qty;
};
dz_diner_reward dz_parse_diner(string page) {
    dz_diner_reward reward;
    string t = dz_plain(page);
    int stop = index_of(t,"train moves ahead to the trackside diner");
    if (stop < 0) return reward;
    string segment = substring(t,stop,min(length(t),stop+500));
    int message = index_of(segment,"diner is serving more of that food you just found");
    int first = index_of(segment,"you acquire");
    if (message < 0 || first < message || first - message > 270 || contains_text(substring(segment,0,first),"somebody dropped some food")) return reward;
    matcher drop = create_matcher("^you acquire(?: an item| the following items?)?[: ]+ *(?:(2) +)?(crappy|decent|good|boss|hunter) brains?\\b(?: *\\((2)\\))?",substring(segment,first));
    if (!find(drop)) return reward;
    reward.kind = group(drop,2);
    reward.qty = (group(drop,1) == "2" || group(drop,3) == "2") ? 2 : 1;
    return reward;
}
int dz_diner_amount(string page) {
    return dz_parse_diner(page).qty;
}
int dz_diner_total() {
    if (get_property("donZ_dinerRun") != dz_run_key()) return 0;
    int total = 0;
    foreach kind in $strings[crappy,decent,good,boss,hunter]
        total += get_property("donZ_diner_" + kind).to_int();
    return total;
}
string dz_diner_summary() {
    if (dz_diner_total() == 0) return "";
    string counts = "";
    foreach kind in $strings[crappy,decent,good,boss,hunter] {
        int qty = get_property("donZ_diner_" + kind).to_int();
        if (qty > 0) counts += (counts == "" ? "" : ", ") + kind + " " + qty;
    }
    return " (" + counts + ")";
}
void dz_diner_observe(string page) {
    // A station can pay out before the fight ends.
    if (!contains_text(page,"Trackside Diner")) return;
    dz_diner_reward reward = dz_parse_diner(page);
    if (reward.qty == 0) return;
    int position = get_property("trainsetPosition").to_int();
    if (get_property("donZ_dinerRun") != dz_run_key()) {
        foreach kind in $strings[crappy,decent,good,boss,hunter] set_property("donZ_diner_" + kind,0);
        set_property("donZ_dinerRun",dz_run_key());
    } else if (position <= get_property("donZ_dinerPosition").to_int()) return;
    string key = "donZ_diner_" + reward.kind;
    set_property("donZ_dinerPosition",position);
    set_property(key,get_property(key).to_int()+reward.qty);
    print("[Don Zombie] Diner +" + reward.qty + " " + reward.kind + (reward.qty == 1 ? " brain" : " brains") + " | confirmed this run " + dz_diner_total(), "green");
}
