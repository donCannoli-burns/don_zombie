// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// A plan is a multiset. Keep matches in their original sockets, including
// duplicates, and fill empty slots before displacing unrelated gems.
slot dz_socket(int n) { return to_slot("codpiece" + n); }
item [int] dz_mounted() {
    item [int] gems;
    for i from 1 to 5 gems[i] = equipped_item(dz_socket(i));
    return gems;
}
boolean dz_separate(item gem) {
    return $items[blood cubic zirconia,Peridot of Peril,Heartstone] contains gem;
}
item dz_mix(string profile) {
    switch (profile) {
        case "pool": return $item[giant pearl];
        case "cold": return $item[glacial sapphire];
        case "init": return $item[big bumboozer marble];
    }
    return $item[massive gemstone];
}
int dz_copies(item [int] gems, item it) {
    int n = 0;
    foreach i,gem in gems if (gem == it) n++;
    return n;
}
item [int] dz_plan_cod(string profile, item [int] current, int [item] loose) {
    int [item] wanted;
    item [int] priority;
    item [int] result;
    item mix = dz_mix(profile);
    priority[0] = mix;
    priority[1] = $item[massive gemstone];
    priority[2] = $item[giant pearl];
    priority[3] = $item[glacial sapphire];
    priority[4] = $item[big bumboozer marble];
    int left = 5;
    foreach k,it in priority {
        int limit = k == 0 && it != $item[massive gemstone] ? 2 : left;
        int n = min(limit,loose[it]+dz_copies(current,it)-wanted[it]);
        wanted[it] += n;
        left -= n;
    }
    for i from 1 to 5 {
        item it = current[i];
        if (wanted[it] > 0) {
            result[i] = it;
            wanted[it] -= 1;
        }
    }
    // An automatic pull in a socket goes back into inventory even if
    // there is no replacement. Keep other spares if inventory runs out.
    for pass from 1 to 2 {
        for i from 1 to 5 {
            if (result contains i) continue;
            if (pass == 1 && current[i] != $item[none] && !dz_separate(current[i])) continue;
            result[i] = dz_separate(current[i]) ? $item[none] : current[i];
            foreach k,it in priority {
                if (wanted[it] < 1) continue;
                result[i] = it;
                wanted[it] -= 1;
                break;
            }
        }
    }
    return result;
}
float dz_cod_mod(item [int] gems, string mod) {
    float value = numeric_modifier($item[The Eternity Codpiece],mod);
    foreach i,it in gems if (it != $item[none]) value += numeric_modifier("EternityCodpiece:"+it,mod);
    return value;
}
string dz_cod_stats(item [int] gems) {
    string result = "";
    foreach mod in $strings[Item Drop,Pool Skill,Cold Resistance,Initiative,Monster Level,Spooky Resistance,Familiar Weight,Adventures] {
        float value = dz_cod_mod(gems,mod);
        if (value != 0) result += " | " + mod + " +" + value.to_int() + ((mod == "Item Drop" || mod == "Initiative") ? "%" : "");
    }
    return "All attributes +5" + result;
}
boolean dz_cod_available() {
    item cod = $item[The Eternity Codpiece];
    return have_equipped(cod) || item_amount(cod) > 0;
}
boolean dz_cod_in_run() {
    return dz_current() && my_path() == $path[Zombie Slayer] && !in_hardcore() &&
        !get_property("kingLiberated").to_boolean() && dz_cod_available() && auto_can_equip($item[The Eternity Codpiece]);
}
boolean dz_has_goal(string req, string goal) {
    // Avoid negative objectives, e.g. -item, or names inside an equip clause.
    return find(create_matcher("(?i)(?:^|,)\\s*\\+?\\s*(?:[0-9]*\\.?)?[0-9]*\\s*(?:" + goal + ")(?:\\s|,|$)",req));
}
string dz_cod_bonus(string req, item [int] gems) {
    if (contains_text(to_lower_case(req),"eternity codpiece") || contains_text(req,"12067")) return req;
    // Mafia calculates the actual gem modifiers in the final loadout. A small
    // bonus gets the accessory into consideration without counting them twice.
    boolean relevant =
        (dz_has_goal(req,"item(?: drop)?") && dz_cod_mod(gems,"Item Drop") > 0) ||
        (dz_has_goal(req,"ini|init|initiative|combat initiative") && dz_cod_mod(gems,"Initiative") > 0) ||
        (dz_has_goal(req,"pool skill") && dz_cod_mod(gems,"Pool Skill") > 0) ||
        (dz_has_goal(req,"ml|monster level") && dz_cod_mod(gems,"Monster Level") > 0) ||
        (dz_has_goal(req,"familiar weight|familiar wt|fam weight") && dz_cod_mod(gems,"Familiar Weight") > 0) ||
        (dz_has_goal(req,"adv|adventures") && dz_cod_mod(gems,"Adventures") > 0);
    if (!relevant && dz_has_goal(req,"(?:all|cold|hot|sleaze|spooky|stench) res(?:istance)?")) {
        foreach elem in $strings[cold,hot,sleaze,spooky,stench]
            if (dz_has_goal(req,"(?:all|"+elem+") res(?:istance)?") && dz_cod_mod(gems,elem+" Resistance") > 0) relevant = true;
    }
    return relevant ? req + ", +1bonus The Eternity Codpiece" : req;
}
string dz_cod_max(string req) {
    if (!dz_cod_in_run()) return req;
    return dz_cod_bonus(req,dz_mounted());
}
void dz_cod_status() {
    if (!dz_cod_available()) {
        auto_log_info("Eternity Codpiece unavailable in inventory or equipped.");
        return;
    }
    item [int] gems = dz_mounted();
    string list = "";
    foreach i,it in gems list += (i==1 ? "" : " / ") + it;
    auto_log_info("Codpiece " + (have_equipped($item[The Eternity Codpiece]) ? "worn" : "in inventory") + " | " + list);
    auto_log_info("Codpiece bonuses | " + dz_cod_stats(gems));
}
