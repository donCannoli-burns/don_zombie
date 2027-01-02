// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Called through Autoscend's ML provider, never as a general mood or MP burn.
boolean dz_bath_skip = false;
// Keep the routine XP pass from adding 30 turns of ML with no minions
// for healing. Explicit quest ML requests still use the usual checks.
boolean dz_skip_routine_bath(location place, int horde, boolean avoidCombat) {
    return horde <= 0 || place == $location[The eXtreme Slope] || avoidCombat;
}
int dz_bath_limit(string setting) {
    if (setting == "" || setting == "auto") return 3;
    if (find(create_matcher("^[0-5]$",setting))) return setting.to_int();
    return 0;
}
int dz_bath_casts() {
    string n = get_property("_bczBloodBathCasts");
    if (!find(create_matcher("^[0-9]{1,3}$",n))) return -1;
    return n.to_int();
}
// Only quote costs the route will pay. The next tier jumps to 370.
int dz_bath_cost(int used) {
    switch (used) {
        case 0: return 11;
        case 1: return 23;
        case 2: return 37;
        case 3: return 110;
        case 4: return 230;
    }
    return -1;
}
int dz_bath_bonus(int level) {
    return min(5 * level,75);
}
// Leave long XP buffs off while the Trapper can send us to the Slope.
// Step 3 means the mountain route has been cleared.
boolean dz_slope_pending(int level, int trapper) {
    return level >= 8 && trapper < 3;
}
// Autoscend requires more than five expected hits of HP to use Plague Claws.
// expected_damage already includes current ML. Estimate only the extra attack
// from a proposed increase, without relying on mitigation of that increase.
int dz_projected_hit(int hit, int attack, int moxie, int extra) {
    return max(1,hit) + (extra + 3) / 4 + max(0,attack + extra - moxie) - max(0,attack - moxie);
}
boolean dz_ml_risky(location place, int extra) {
    if (place == $location[none]) return false;
    foreach foe, rate in appearance_rates(place) {
        if (rate <= 0 || foe == $monster[none]) continue;
        int hit = dz_projected_hit(expected_damage(foe),monster_attack(foe),my_buffedstat($stat[Moxie]),extra);
        if (my_hp() <= 5 * hit) return true;
    }
    return false;
}
// Only routine leveling backs off here. Preserve dedicated quest and boss MCD settings.
boolean dz_defensive_ml(location place, boolean questML) {
    if (questML || $locations[The Boss Bat's Lair,Haert of the Cyrpt,Throne Room] contains place) return false;
    if (place == $location[The eXtreme Slope]) return true;
    if (my_mp() == 0 && my_hp() * 4 <= my_maxhp() * 3) return true;
    return dz_ml_risky(place,max(0,highest_available_mcd() - current_mcd()));
}
boolean dz_hold_bath(location place, boolean questML, boolean avoidCombat) {
    if (dz_skip_routine_bath(place,my_mp(),avoidCombat)) return true;
    if (questML) return false;
    if (have_effect($effect[Bloodbathed]) > 0) return true;
    if (dz_slope_pending(my_level(),internalQuestStatus("questL08Trapper"))) return true;
    int extra = dz_bath_bonus(my_level()) + max(0,highest_available_mcd() - current_mcd());
    return dz_ml_risky(place,extra);
}
string dz_bath_reason(int level, int used, int daily, int surplus, int duration, int ml, int ceiling, boolean avoid) {
    if (daily <= 0) return "disabled";
    if (duration > 0) return "already active";
    if (avoid) return "noncombat priority";
    int cost = dz_bath_cost(used);
    if (used < 0) return "unknown cast count";
    if (used >= daily || cost <= 0) return "daily limit";
    if (level < 10 && used >= 3) return "wait for level 10";
    if (surplus <= cost) return "protect current level";
    if (ceiling <= 0 || ml + dz_bath_bonus(level) > ceiling) return "ML limit";
    return "";
}
int dz_bath_ceiling() {
    string setting = get_property("auto_MLSafetyLimit");
    if (setting == "") return 150;
    if (!find(create_matcher("^[0-9]{1,6}$",setting))) return 0;
    return setting.to_int();
}
item dz_gem_source(item gem) {
    item cod = $item[The Eternity Codpiece];
    boolean socketed = auto_isInEternityCodpiece(gem);
    if (have_equipped(gem)) return gem;
    if (socketed && have_equipped(cod)) return cod;
    if (item_amount(gem) > 0 && auto_can_equip(gem)) return gem;
    if (socketed && item_amount(cod) > 0 && auto_can_equip(cod)) return cod;
    return $item[none];
}
item dz_bath_source() {
    return dz_gem_source($item[blood cubic zirconia]);
}
string dz_bath_block() {
    if (my_path() != $path[Zombie Slayer] || in_hardcore() || my_class() != $class[Zombie Master] ||
        !dz_current() || get_property("kingLiberated").to_boolean()) return "outside an active Don Zombie run";
    int used = dz_bath_casts();
    int spare = my_basestat($stat[submuscle]) - floor(level_to_min_substat(my_level()));
    string why = dz_bath_reason(my_level(),used,dz_bath_limit(get_property("donZ_bczMaxCasts")),
        spare,have_effect($effect[Bloodbathed]),monster_level_adjustment(),dz_bath_ceiling(),dz_bath_skip || auto_haveQueuedForcedNonCombat());
    if (why != "") return why;
    if (get_property("_donZ_bathPending") == used.to_string()) return "previous cast unconfirmed";
    if (current_round() > 0 || handling_choice() || in_multi_fight() || choice_follows_fight() || fight_follows_choice()) return "encounter open";
    if (dz_bath_source() == $item[none]) return "no usable BCZ or socketed Codpiece";
    if (!auto_wantToBCZ($skill[BCZ: Blood Bath])) return "Autoscend stat or skill restriction";
    return "";
}
slot dz_buff_slot() {
    if (equipped_item($slot[acc3]) == $item[none]) return $slot[acc3];
    if (equipped_item($slot[acc2]) == $item[none]) return $slot[acc2];
    if (equipped_item($slot[acc1]) == $item[none]) return $slot[acc1];
    return $slot[acc3];
}
boolean dz_bath_confirmed(int used, int now, int turns) {
    return used >= 0 && now == used + 1 && turns > 0;
}
boolean dz_bath_try(boolean speculative) {
    if (dz_bath_block() != "") return false;
    if (speculative) return true;
    item source = dz_bath_source();
    int used = dz_bath_casts();
    int before = monster_level_adjustment();
    slot where = dz_buff_slot();
    item old = equipped_item(where);
    boolean swap = !have_equipped(source);
    // A BCZ sitting in inventory does not grant the skill until worn.
    try {
        if (swap && (!equip(where,source) || equipped_item(where) != source)) return false;
        if (!have_skill($skill[BCZ: Blood Bath]) || dz_bath_casts() != used || dz_bath_block() != "") return false;
        // Leave a daily marker across lag or an interruption. Never repeat an uncertain spend.
        set_property("_donZ_bathPending",used);
        use_skill(1,$skill[BCZ: Blood Bath]);
    } finally {
        if (swap && equipped_item(where) != old) {
            equip(where,old);
            if (equipped_item(where) != old)
                abort("[Don Zombie] Could not restore " + old + " in " + where + " after BCZ. Check gear in relay.");
        }
    }
    // Refresh a stale modifier before Autoscend checks its other ML sources.
    if (monster_level_adjustment() < before + dz_bath_bonus(my_level()) || have_effect($effect[Bloodbathed]) == 0)
        refresh_status();
    int turns = have_effect($effect[Bloodbathed]);
    if (!dz_bath_confirmed(used,dz_bath_casts(),turns))
        abort("[Don Zombie] Blood Bath unconfirmed. Check the effect and _bczBloodBathCasts before resuming.");
    remove_property("_donZ_bathPending");
    if (monster_level_adjustment() <= before)
        abort("[Don Zombie] Bloodbathed is active but Mafia still shows no ML gain. Check status before adding more ML.");
    auto_log_info("Bloodbathed for " + turns + " turns | ML " + before + " -> " + monster_level_adjustment()
        + " | cast " + (used+1) + " | cost " + dz_bath_cost(used) + " Muscle substats", "blue");
    return true;
}
void dz_bath_status() {
    int used = dz_bath_casts();
    int cost = dz_bath_cost(used);
    int daily = dz_bath_limit(get_property("donZ_bczMaxCasts"));
    string why = dz_bath_block();
    auto_log_info("BCZ Blood Bath | " + (daily == 0 ? "off" : daily+" per day") + " | casts today " + (used < 0 ? "unknown" : used.to_string())
        + " | Bloodbathed " + have_effect($effect[Bloodbathed]) + " turns | current ML " + monster_level_adjustment()
        + " | bonus +" + dz_bath_bonus(my_level()) + " ML | ceiling " + dz_bath_ceiling());
    auto_log_info("BCZ source " + dz_bath_source() + " | next cost " + (cost > 0 ? cost+" Muscle substats" : "outside supported range")
        + " | " + (why == "" ? "available for explicit quest ML" : why));
    if (dz_softcore_zombie() && dz_slope_pending(my_level(),internalQuestStatus("questL08Trapper")))
        auto_log_info("Routine Blood Bath on hold until you clear the mountain. Existing turns run out naturally.");
}
void dz_bath_config(string setting) {
    if (setting != "" && my_id().to_int() <= 0) {
        auto_log_error("Log in before changing the character's Blood Bath limit.");
        return;
    }
    if (setting == "off") setting = "0";
    if (setting == "auto") remove_property("donZ_bczMaxCasts");
    else if (find(create_matcher("^[0-5]$",setting))) set_property("donZ_bczMaxCasts",setting);
    else if (setting != "") { auto_log_error("Use don_zombie ml [auto|off|0-5]. Settings unchanged."); return; }
    dz_bath_status();
}
