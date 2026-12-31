// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Leave the phone, choices and lodestone to the player. Only the separate
// "rift free" command can request a Rift, through an already selected entrance.
boolean dz_is_rift(location loc) {
    return loc == $location[Shadow Rift] || loc.zone == "Shadow Rift";
}
location dz_rift_entrance(string ingress) {
    switch (ingress) {
    case "desertbeach": return $location[Shadow Rift (Desert Beach)];
    case "forestvillage": return $location[Shadow Rift (Forest Village)];
    case "mclargehuge": return $location[Shadow Rift (Mt. McLargeHuge)];
    case "beanstalk": return $location[Shadow Rift (Somewhere Over the Beanstalk)];
    case "manor3": return $location[Shadow Rift (Spookyraven Manor Third Floor)];
    case "8bit": return $location[Shadow Rift (The 8-Bit Realm)];
    case "pyramid": return $location[Shadow Rift (The Ancient Buried Pyramid)];
    case "giantcastle": return $location[Shadow Rift (The Castle in the Clouds in the Sky)];
    case "woods": return $location[Shadow Rift (The Distant Woods)];
    case "hiddencity": return $location[Shadow Rift (The Hidden City)];
    case "cemetery": return $location[Shadow Rift (The Misspelled Cemetary)];
    case "plains": return $location[Shadow Rift (The Nearby Plains)];
    case "town_right": return $location[Shadow Rift (The Right Side of the Tracks)];
    }
    return $location[none];
}
boolean dz_rift_target(location loc, string kind, string target) {
    if (!dz_is_rift(loc) || loc == $location[Shadow Rift] || target == "") return false;
    if (kind == "artifact")
        return $strings[shadow lighter,shadow heptahedron,shadow bucket,shadow heart,shadow snowflake,shadow wave] contains target;
    if (kind != "items") return false;
    foreach m in get_location_monsters(loc)
        foreach drop in item_drops(m)
            if (to_string(drop) == target) return true;
    return false;
}
string dz_rift_reason(string quest, int affinity, int remaining, boolean stone, location loc, string kind, string target) {
    if (quest != "started") return "No active unfinished Rufus quest.";
    if (affinity <= 0) return "Shadow Affinity is gone. No paid fights.";
    if (stone) return "Use or keep your lodestone manually.";
    if (remaining <= 0 || remaining > 11) return "Check the next Rift choice in relay.";
    if (loc == $location[none]) return "Choose your entrance manually first.";
    if (kind == "entity") return "Handle entity quests manually.";
    if (!dz_rift_target(loc,kind,target)) return "Unverified target or wrong entrance for this quest.";
    return "";
}
string dz_rift_reason() {
    return dz_rift_reason(get_property("questRufus"),have_effect($effect[Shadow Affinity]),
        get_property("encountersUntilSRChoice").to_int(),item_amount($item[Rufus\'s shadow lodestone]) > 0,
        dz_rift_entrance(get_property("shadowRiftIngress")),get_property("rufusQuestType"),get_property("rufusQuestTarget"));
}
void dz_rift_status() {
    string quest = get_property("questRufus");
    if (quest == "") quest = "unknown";
    if (quest == "started" || quest == "step1") quest += " " + get_property("rufusQuestType") + " " + get_property("rufusQuestTarget");
    print("[Don Zombie] Normal runs skip Rifts | Rufus " + quest + " | entrance " +
        dz_rift_entrance(get_property("shadowRiftIngress")) + " | Shadow Affinity " + have_effect($effect[Shadow Affinity]) +
        " | fights today " + get_property("_shadowRiftCombats").to_int() + " | until choice " + get_property("encountersUntilSRChoice").to_int());
}
// Ignore all physical damage. Leave headroom for scaling, misses and rounding.
boolean dz_rift_can_hit(int hit, int defense, int dmg, int hp, int rounds) {
    return rounds > 0 && hp > 0 && defense > 0 && hit >= defense+25 && dmg > 0 && dmg*rounds >= hp;
}
int dz_rift_damage(monster m) {
    int resist = max(m.elemental_resistance,get_property("_shadowRiftCombats").to_int()) + 5;
    int total = 0;
    foreach el in $elements[hot,cold,spooky,stench,sleaze]
        total += max(0,floor(numeric_modifier(damageModifier(el)) * max(0,100-resist) / 100.0));
    return total;
}
string dz_rift_ready(location loc) {
    string reason = dz_rift_reason();
    if (reason != "") return reason;
    if (loc != dz_rift_entrance(get_property("shadowRiftIngress")) || !can_adventure(loc))
        return "Entrance changed or unavailable.";
    if (get_property("noncombatForcerActive").to_boolean()) return "Preserving a queued noncombat.";
    if (my_inebriety() > inebriety_limit() || have_effect($effect[Beaten Up]) > 0 || my_adventures() < 1)
        return "Check inebriety, health and adventures.";
    boolean[monster] foes = get_location_monsters(loc);
    if (count(foes) == 0) return "Unknown Rift opponents.";
    foreach m in foes {
        if (m.boss || !auto_isShadowRiftMonster(m)) return "Unexpected opponent " + m;
        // Mafia increments _shadowRiftCombats on entry, then recalculates stats.
        if (!dz_rift_can_hit(buffed_hit_stat(),monster_defense(m)+5,dz_rift_damage(m),monster_hp(m)+10,3))
            return "Need more accuracy or elemental weapon damage for " + m;
        if (my_hp() <= 5 * (5 + max(1,expected_damage(m)))) return "Low HP for " + m;
    }
    return "";
}
int dz_rift_last_hp = 0;
string dz_rift_combat(int round, monster enemy, string text) {
    if (!auto_isShadowRiftMonster(enemy) || enemy.boss || round >= 4 ||
        (round > 0 && monster_hp() >= dz_rift_last_hp) || my_hp() <= 2 * max(1,expected_damage()) ||
        !dz_rift_can_hit(buffed_hit_stat(),monster_defense(),dz_rift_damage(enemy),monster_hp(),4-round))
        abort("[Don Zombie] Stopped Rift combat to protect your horde. Finish in relay.");
    dz_rift_last_hp = monster_hp();
    return "attack with weapon";
}
boolean dz_rift_progress(int spent, int lost, int hordeCost, int newFights, int countdown) {
    return spent == 0 && lost <= 0 && hordeCost <= 0 && newFights == 1 && countdown == 1;
}
void dz_idle();
void dz_rift_free() {
    dz_guard();
    dz_idle();
    location loc = dz_rift_entrance(get_property("shadowRiftIngress"));
    int budget = min(11,have_effect($effect[Shadow Affinity]));
    if (budget <= 0) { print("[Don Zombie] " + dz_rift_reason(),"blue"); return; }
    for (int i=0; i<budget; i++) {
        dz_guard();
        string reason = dz_rift_ready(loc);
        if (reason != "") { print("[Don Zombie] " + reason,"blue"); return; }
        int affinity = have_effect($effect[Shadow Affinity]);
        int turns = my_turncount();
        int adv = my_adventures();
        int horde = my_mp();
        int fights = get_property("_shadowRiftCombats").to_int();
        int remaining = get_property("encountersUntilSRChoice").to_int();
        dz_rift_last_hp = 0;
        print("[Don Zombie] Free fight at " + loc + " | Affinity " + affinity,"blue");
        if (!adv1(loc,-1,"dz_rift_combat")) abort("[Don Zombie] Rift request failed. Check relay.");
        dz_idle();
        if (!dz_rift_progress(my_turncount()-turns,adv-my_adventures(),horde-my_mp(),
            get_property("_shadowRiftCombats").to_int()-fights,remaining-get_property("encountersUntilSRChoice").to_int()))
            abort("[Don Zombie] Free Rift progress unconfirmed or a resource was spent. No retry. Check relay.");
        if (have_effect($effect[Shadow Affinity]) >= affinity) {
            print("[Don Zombie] Shadow Affinity did not count down. Stopping before another fight.","red");
            return;
        }
    }
    dz_rift_status();
}
