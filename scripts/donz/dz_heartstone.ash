// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Only the three out-of-combat unlocks. KoLmafia names BUDS "Pals".
string dz_heart_key(effect buff) {
    switch (buff) {
        case $effect[Ultraheart]: return "Buff";
        case $effect[Best Pals]: return "Pals";
        case $effect[Lucky!]: return "Luck";
    }
    return "";
}
skill dz_heart_skill(effect buff) {
    switch (buff) {
        case $effect[Ultraheart]: return $skill[Heartstone: %buff];
        case $effect[Best Pals]: return $skill[Heartstone: %pals];
        case $effect[Lucky!]: return $skill[Heartstone: %luck];
    }
    return $skill[none];
}
int dz_heart_left(string key, boolean unlocked, string used) {
    if (!unlocked) return 0;
    if (key == "Luck") return used == "false" ? 1 : 0;
    if ((key == "Buff" || key == "Pals") && find(create_matcher("^[0-5]$",used))) return 5 - used.to_int();
    return 0;
}
int dz_heart_left(effect buff) {
    string key = dz_heart_key(buff);
    return dz_heart_left(key,get_property("heartstone"+key+"Unlocked").to_boolean(),get_property("_heartstone"+key+"Used"));
}
boolean dz_heart_due(effect buff, effect requested, int duration, int left, boolean familiarOut) {
    if (duration > 0 || left < 1 || dz_heart_key(buff) == "") return false;
    if (buff == $effect[Best Pals] && !familiarOut) return false;
    // Routine preparation never consumes the once-per-day clover replacement.
    return requested == buff || (requested == $effect[none] && buff != $effect[Lucky!]);
}
boolean dz_heart_enabled() {
    return get_property("donZ_heartstoneMode") != "off";
}
string dz_heart_pending(effect buff) {
    return "_donZ_heart" + dz_heart_key(buff) + "Pending";
}
boolean dz_heart_ready(effect buff, effect requested) {
    return dz_heart_due(buff,requested,have_effect(buff),dz_heart_left(buff),my_familiar() != $familiar[none]) &&
        get_property(dz_heart_pending(buff)) != dz_run_key() && auto_is_valid(dz_heart_skill(buff));
}
boolean dz_heart_cast(effect buff) {
    skill sk = dz_heart_skill(buff);
    int left = dz_heart_left(buff);
    if (!dz_heart_ready(buff,buff)) return false;
    // Leave a guard across a lost response. A new day or ascension clears it.
    string pending = dz_heart_pending(buff);
    set_property(pending,dz_run_key());
    if (!auto_have_skill(sk)) {
        print("[Don Zombie] " + sk + " unavailable while equipped. Check Heartstone unlocks.", "red");
        return false;
    }
    use_skill(1,sk);
    if (have_effect(buff) == 0) refresh_status();
    boolean active = have_effect(buff) > 0;
    if (active && dz_heart_left(buff) == left - 1) remove_property(pending);
    else {
        print("[Don Zombie] Could not confirm both the effect and daily count for " + sk + ". Pausing this skill for today.", "red");
        if (!active && buff == $effect[Lucky!]) abort("[Don Zombie] Check Lucky! before spending another clover source.");
    }
    return active;
}
// A single temporary accessory swap covers both routine buffs. Explicit
// provider requests and speculative checks only consider their own effect.
boolean dz_heart_use(effect requested, boolean speculative) {
    if (!dz_heart_enabled() || !dz_current() || !dz_softcore_zombie() || current_round() > 0 ||
        handling_choice() || in_multi_fight() || choice_follows_fight() || fight_follows_choice()) return false;
    boolean [effect] due;
    foreach buff in $effects[Ultraheart,Best Pals,Lucky!] {
        if (dz_heart_ready(buff,requested)) due[buff] = true;
    }
    if (count(due) == 0) return false;
    item source = dz_gem_source($item[Heartstone]);
    if (source == $item[none]) return false;
    if (speculative) return true;
    slot where = dz_buff_slot();
    item old = equipped_item(where);
    boolean swap = !have_equipped(source);
    boolean applied = false;
    try {
        if (swap && (!equip(where,source) || equipped_item(where) != source)) return false;
        foreach buff in due if (dz_heart_cast(buff)) applied = true;
    } finally {
        if (swap && equipped_item(where) != old) {
            equip(where,old);
            if (equipped_item(where) != old)
                abort("[Don Zombie] Could not restore " + old + " in " + where + " after Heartstone. Check gear in relay.");
        }
    }
    return applied;
}
void dz_heart_config(string mode) {
    if (mode == "on" || mode == "off") set_property("donZ_heartstoneMode",mode);
    item source = dz_gem_source($item[Heartstone]);
    string locationText = "no usable source";
    if (source == $item[Heartstone]) locationText = have_equipped(source) ? "worn" : "in inventory";
    else if (source == $item[The Eternity Codpiece]) locationText = "socketed in " + source;
    else if (storage_amount($item[Heartstone]) > 0) locationText = "in storage";
    string line = "Heartstone | " + (dz_heart_enabled() ? "on" : "off") + " | " + locationText;
    foreach buff in $effects[Ultraheart,Best Pals,Lucky!] {
        string key = dz_heart_key(buff);
        string state = !get_property("heartstone"+key+"Unlocked").to_boolean() ? "locked" :
            (get_property(dz_heart_pending(buff)) == dz_run_key() ? "paused" : dz_heart_left(buff) + " left");
        line += " | " + buff + " " + state + " (" + have_effect(buff) + " turns)";
    }
    print(line);
}
