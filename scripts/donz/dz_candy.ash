// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Counting free fights must never open the town map. KoLmafia tracks
// unvisited dark houses as uppercase D and marks a selection before reply.
boolean dz_block_valid(string block) {
    return find(create_matcher("^[DdLlSs]{12}$",block));
}
int dz_dark_houses(string block) {
    if (!dz_block_valid(block)) return 0;
    int n = 0;
    matcher dark = create_matcher("D",block);
    while (find(dark)) n++;
    return n;
}
boolean dz_block_paused = false;
int dz_candy_left() {
    if (dz_block_paused || !auto_is_valid($item[map to a candy-rich block])) return 0;
    if (!get_property("_mapToACandyRichBlockUsed").to_boolean())
        return item_amount($item[map to a candy-rich block]) > 0 ? 5 : 0;
    return dz_dark_houses(get_property("_trickOrTreatBlock"));
}
// Require a live link, the right kind of house and an unused matching slot.
// A cached layout alone is insufficient to send a house selection.
int dz_house(string page, string block, string kind) {
    if (!dz_block_valid(block) || !(kind == "D" || kind == "L" || kind == "S")) return -1;
    string image = kind == "S" ? "starhouse" : "house_" + to_lower_case(kind);
    for i from 0 to 11 {
        if (substring(block,i,i+1) != kind) continue;
        if (find(create_matcher("whichhouse="+i+"['\"]?[^0-9>]*>\\s*<img[^>]*?/"+image+"[0-9]*\\.gif",page))) return i;
    }
    return -1;
}
string dz_block_page() {
    string page = visit_url("place.php?whichplace=town&action=town_trickortreat");
    if (handling_choice() && last_choice()==804 && current_round()==0 && dz_block_valid(get_property("_trickOrTreatBlock"))) return page;
    return "";
}
boolean dz_pause_block(string reason) {
    dz_block_paused = true;
    dz_resume_idle();
    print("[Don Zombie] Skipping further candy houses this invocation. " + reason,"red");
    return false;
}
string dz_knock(int house) {
    if (!handling_choice() || !dz_can_leave_block(last_choice(),current_round(),in_multi_fight(),choice_follows_fight(),fight_follows_choice()) || house<0 || house>11)
        abort("[Don Zombie] Candy house no longer available. Check relay.");
    return visit_url("choice.php?whichchoice=804&option=3&whichhouse="+house+"&pwd");
}
boolean dz_candy_block() {
    if (dz_block_paused || !auto_is_valid($item[map to a candy-rich block])) return false;
    boolean fresh = !get_property("_mapToACandyRichBlockUsed").to_boolean();
    string block = get_property("_trickOrTreatBlock");
    if (fresh && item_amount($item[map to a candy-rich block]) < 1) return false;
    if (!fresh && (!dz_block_valid(block) || !find(create_matcher("[DLS]",block)))) return false;
    dz_guard();
    dz_resume_idle();
    string suit = candyBlockOutfit("treat");
    if (suit == "") return dz_pause_block("No usable costume.");
    if (fresh || find(create_matcher("[LS]",block))) {
        if (!is_wearing_outfit(suit) && !outfit(suit)) return dz_pause_block("Could not wear the costume.");
        if (fresh) {
            string old = get_property("choiceAdventure804");
            try {
                set_property("choiceAdventure804",2);
                use(1,$item[map to a candy-rich block]);
            } finally {
                set_property("choiceAdventure804",old);
            }
            dz_resume_idle();
            if (!get_property("_mapToACandyRichBlockUsed").to_boolean()) return dz_pause_block("Map use unconfirmed.");
        }
        string page = dz_block_page();
        boolean [int] visited;
        for attempt from 1 to 12 {
            block = get_property("_trickOrTreatBlock");
            int house = dz_house(page,block,"L");
            boolean star = house < 0;
            if (star) house = dz_house(page,block,"S");
            if (house < 0) break;
            if (visited contains house) return dz_pause_block("House still offered after selection.");
            visited[house] = true;
            page = dz_knock(house);
            if (star && handling_choice() && last_choice()==806 && current_round()==0) page = run_choice(2);
            if (!handling_choice() || last_choice()!=804) {
                dz_idle();
                page = dz_block_page();
            }
        }
        dz_resume_idle();
        if (dz_candy_left()==0) return count(visited)>0;
    }

    // Pre-adventure can use A Zombie Master's Bait (or other choices).
    // Finish it BEFORE opening 804. Never post a house to the old page.
    set_property("nextAdventure",$location[Noob Cave]);
    if (!autoOutfit(suit)) return dz_pause_block("Could not reserve the costume.");
    if (!cli_execute("call donz/dz_pre.ash")) abort("[Don Zombie] Candy fight preparation failed.");
    dz_guard();
    dz_resume_idle();
    if (!is_wearing_outfit(suit)) return dz_pause_block("Costume changed during preparation.");
    remove_property("_auto_combatState");
    set_property("auto_diag_round",0);
    string page = dz_block_page();
    int house = dz_house(page,get_property("_trickOrTreatBlock"),"D");
    if (house < 0) return dz_pause_block("No live dark house available.");
    print("[Don Zombie] Trick-or-Treating at dark house " + house + ".", "blue");
    dz_knock(house);
    if (current_round() < 1 && !fight_follows_choice())
        return dz_pause_block("No confirmed fight. Leaving the map for manual use.");
    run_combat("auto_combatHandler");
    if (choice_follows_fight() && !handling_choice() && current_round()==0 && !in_multi_fight())
        visit_url("choice.php?forceoption=0");
    dz_resume_idle();
    cli_execute("auto_post_adv");
    return true;
}
