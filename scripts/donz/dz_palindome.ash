// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// The normal Palindome task still collects photographs and Volume I.
// Once the shelves are ready, route from the quest log and real ingredients.
boolean dz_photos_ready() {
    if (!hasILoveMeVolI()) return false;
    foreach id in $ints[2259,7264,7263,7265] if (item_amount(to_item(id)) < 1) return false;
    return true;
}
boolean dz_have_gem() {
    return item_amount($item[Mega Gem]) + equipped_amount($item[Mega Gem]) > 0;
}
string dz_stew_stock() {
    string line = "[Don Zombie] Mega Gem | " + get_property("questL11Palindome");
    foreach it in $items[bird rib,lion oil,wet stew,stunt nuts,wet stunt nut stew,Mega Gem]
        line += " | " + it + " " + (item_amount(it) + equipped_amount(it));
    return line;
}
void dz_stew_stop(string reason) {
    print(dz_stew_stock(),"red");
    abort("[Don Zombie] " + reason + " Check the Palindome and inventory before resuming.");
}
// A finished bowl is a quest item. Never try to pull it or farm it as a drop.
string dz_stew_plan(boolean [item] have, boolean [item] pull, int left) {
    if (have[$item[Mega Gem]]) return "boss";
    if (have[$item[wet stunt nut stew]]) return "deliver";
    if (have[$item[wet stew]] && have[$item[stunt nuts]]) return "finish stew";
    if (!have[$item[wet stew]]) {
        if (have[$item[bird rib]] && have[$item[lion oil]]) return "cook base";
        if (left > 0 && pull[$item[wet stew]]) return "pull base";
        // A single remaining pull can avoid the whole Palindome detour for nuts.
        if (left == 1 && !have[$item[stunt nuts]] && pull[$item[stunt nuts]] &&
            !have[$item[bird rib]] && !have[$item[lion oil]]) return "pull nuts";
        if (left > 0 && !have[$item[bird rib]] && pull[$item[bird rib]]) return "pull rib";
        if (left > 0 && !have[$item[lion oil]] && pull[$item[lion oil]]) return "pull oil";
        return "grove";
    }
    if (left > 0 && pull[$item[stunt nuts]]) return "pull nuts";
    return "nuts";
}
boolean [item] dz_stew_attempted;
string dz_stew_next() {
    boolean [item] have;
    boolean [item] pull;
    int left = can_interact() ? 0 : pulls_remaining();
    foreach it in $items[wet stew,stunt nuts,bird rib,lion oil,wet stunt nut stew,Mega Gem] {
        have[it] = item_amount(it) > 0;
        if (left > 0 && !have[it] && !dz_stew_attempted[it] && it.tradeable && storage_amount(it) > 0)
            pull[it] = canPull(it) && auto_is_valid(it);
    }
    have[$item[Mega Gem]] = dz_have_gem();
    return dz_stew_plan(have,pull,left);
}
boolean dz_stew_cook(item a, item b, item product) {
    if (item_amount(a) < 1 || item_amount(b) < 1 || item_amount(product) > 0)
        dz_stew_stop("Unexpected ingredients for " + product + ".");
    print("[Don Zombie] Cooking " + a + " + " + b + " for " + product + ".", "blue");
    autoCraft("cook",1,a,b);
    if (item_amount(product) < 1) dz_stew_stop("Could not confirm cooking " + product + ".");
    return true;
}
boolean dz_stew_pull(item it) {
    dz_stew_attempted[it] = true;
    pullXWhenHaveY(it,1,0);
    if (item_amount(it) > 0) return true;
    print("[Don Zombie] Could not pull " + it + ". Rechecking the recipe.", "blue");
    return false;
}
// Choose the other monster when this fight can already supply one ingredient.
// Never spend Club Across on a wanderer, or on a fight for the last needed drop.
monster dz_grove_victim(monster enemy, boolean rib, boolean oil) {
    if (!($monsters[white lion,whitesnake,white chocolate golem,Knight in White Satin] contains enemy))
        return $monster[none];
    if (!rib && enemy != $monster[whitesnake]) return $monster[whitesnake];
    if (!oil && enemy != $monster[white lion]) return $monster[white lion];
    return $monster[none];
}
boolean dz_grove_club = false;
int dz_ingredient_tries = 0;
string dz_ingredient_goal = "";
boolean dz_stew_farm(boolean grove) {
    location place = grove ? $location[Whitey's Grove] : $location[Inside the Palindome];
    phylum kind = grove ? $phylum[beast] : $phylum[dude];
    if (get_property("screechCombats").to_int() > 0 && is_banished(kind)) {
        set_property("screechDelay",kind);
        return false;
    }
    string goal = "stunt nuts";
    if (grove) goal = item_amount($item[bird rib]) > 0 ? "lion oil" :
        item_amount($item[lion oil]) > 0 ? "bird rib" : "bird rib and lion oil";
    if (dz_ingredient_goal != goal) {
        dz_ingredient_goal = goal;
        dz_ingredient_tries = 0;
    }
    if (dz_ingredient_tries >= 8) dz_stew_stop("Eight attempts without " + goal + " at " + place + ".");
    print("[Don Zombie] Looking for " + goal + " at " + place + " (" + (dz_ingredient_tries+1) + "/8).", "blue");
    equipBaseline();
    if (!grove && !autoEquip($slot[acc3],$item[486])) dz_stew_stop("Could not request the Talisman.");
    item club = $item[legendary seal-clubbing club];
    boolean useClub = grove && (item_amount(club) > 0 || have_equipped(club)) &&
        auto_clubEmAcrossTheBattlefieldsRemaining() > 0 && autoEquip($slot[weapon],club);
    addToMaximize("5item");
    providePlusCombat(15,place,false);
    dz_guard();
    dz_idle();
    if (!auto_unreservedAdvRemaining() || almostRollover()) return false;
    string old = get_property("choiceAdventure1589");
    boolean acted;
    try {
        dz_grove_club = useClub;
        dz_ingredient_tries++;
        acted = autoAdv(1,place);
    } finally {
        dz_grove_club = false;
        if (get_property("choiceAdventure1589") != old) set_property("choiceAdventure1589",old);
    }
    dz_idle();
    if (!acted) dz_stew_stop("Could not adventure at " + place + " for " + goal + ".");
    return true;
}
void dz_wear_talisman() {
    if (!have_equipped($item[486]) && (!equip($slot[acc3],$item[486]) || !have_equipped($item[486])))
        dz_stew_stop("Could not equip the Talisman.");
}
boolean dz_pal_photos() {
    useILoveMeVolI();
    dz_wear_talisman();
    visit_url("place.php?whichplace=palindome&action=pal_drlabel");
    if (!handling_choice() || last_choice() != 872) dz_stew_stop("Expected Dr. Awkward's photo shelves.");
    run_choice(1,"photo1=2259&photo2=7264&photo3=7263&photo4=7265");
    dz_idle();
    if (internalQuestStatus("questL11Palindome") < 1) dz_stew_stop("Could not confirm the photographs.");
    return true;
}
boolean dz_meet_alarm(int stage) {
    if (stage == 1) {
        if (item_amount($item[7270]) == 0 || !use(1,$item[7270])) dz_stew_stop("Could not read Volume II.");
        set_property("_auto_forcePokefamRestore",true);
        acquireHP();
    }
    dz_wear_talisman();
    dz_idle();
    visit_url("place.php?whichplace=palindome&action=pal_mrlabel");
    dz_idle();
    if (dz_have_gem()) {
        print("[Don Zombie] Mr. Alarm gave us the Mega Gem. Ready for Dr. Awkward.", "green");
        return true;
    }
    if (stage < 3 && internalQuestStatus("questL11Palindome") >= 3) return true;
    dz_stew_stop(stage < 3 ? "Mr. Alarm did not request the stew." : "Mr. Alarm did not give us the Mega Gem.");
    return false;
}
// Dispatch the boss without re-entering Autoscend's ingredient and photo loops.
// The bypass helper checks the actual gear again after dz_pre has maximized.
boolean dz_pal_boss() {
    if (!autoEquip($slot[acc2],$item[Mega Gem]) || !autoEquip($slot[acc3],$item[486]))
        dz_stew_stop("Could not request both accessories for Dr. Awkward.");
    string [int] pages;
    int option = random(3) + 1;
    pages[0] = "place.php?whichplace=palindome&action=pal_drlabel";
    pages[1] = "choice.php?pwd&whichchoice=131&option=" + option;
    string prior = get_property("choiceAdventure131");
    try {
        set_property("choiceAdventure131",option);
        set_property("auto_nextEncounter","Dr. Awkward");
        autoAdvBypass(0,pages,$location[Noob Cave],"");
    } finally {
        set_property("choiceAdventure131",prior);
        set_property("auto_nextEncounter","");
    }
    dz_idle();
    if (internalQuestStatus("questL11Palindome") <= 5 && item_amount($item[2268]) < 1)
        dz_stew_stop("Could not confirm Dr. Awkward's defeat.");
    return true;
}
boolean dz_palindome() {
    int stage = internalQuestStatus("questL11Palindome");
    if (stage < 0 || stage > 5 || !possessEquipment($item[486])) return false;
    if (!auto_unreservedAdvRemaining() || get_property("_auto_doneToday").to_boolean() ||
        my_inebriety() > inebriety_limit() || almostRollover()) return false;
    dz_guard();
    dz_idle();
    if (stage == 0) return dz_photos_ready() ? dz_pal_photos() : L11_palindome();
    if (stage < 3 && !dz_have_gem()) return dz_meet_alarm(stage);
    // Never farm another bowl against a stale delivery or boss flag.
    if (!dz_have_gem() && (stage == 5 || (stage == 4 && item_amount($item[wet stunt nut stew]) == 0))) {
        cli_execute("refresh inventory");
        if (stage == 5 && !dz_have_gem()) dz_stew_stop("The quest requires the Mega Gem but it is missing.");
        if (!dz_have_gem() && item_amount($item[wet stunt nut stew]) == 0)
            dz_stew_stop("The quest says to deliver the stew but it is missing.");
    }
    // Re-evaluate after each action. A failed storage request is excluded for this run.
    while (true) {
        string plan = dz_stew_next();
        switch (plan) {
            case "boss": return dz_pal_boss();
            case "deliver": return dz_meet_alarm(stage);
            case "cook base": return dz_stew_cook($item[bird rib],$item[lion oil],$item[wet stew]);
            case "finish stew": return dz_stew_cook($item[wet stew],$item[stunt nuts],$item[wet stunt nut stew]);
            case "pull base": if (dz_stew_pull($item[wet stew])) return true; break;
            case "pull nuts": if (dz_stew_pull($item[stunt nuts])) return true; break;
            case "pull rib": if (dz_stew_pull($item[bird rib])) return true; break;
            case "pull oil": if (dz_stew_pull($item[lion oil])) return true; break;
            case "grove": return dz_stew_farm(true);
            case "nuts": return dz_stew_farm(false);
            default: dz_stew_stop("Unexpected recipe state."); return false;
        }
    }
    return false;
}
