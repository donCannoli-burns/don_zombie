// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// User-facing tools. Setup always borrows from the character's current clan.
void dz_idle() {
    if (current_round() > 0 || handling_choice() || in_multi_fight() || choice_follows_fight() || fight_follows_choice())
        abort("[Don Zombie] Finish the open encounter in relay first. Round " + current_round() +
            " | choice " + (handling_choice() ? last_choice() : 0) + " | multi-fight " + in_multi_fight() +
            " | choice after fight " + choice_follows_fight() + " | fight after choice " + fight_follows_choice());
}
boolean dz_can_leave_block(int choice, int round, boolean multi, boolean pendingChoice, boolean pendingFight) {
    return choice == 804 && round == 0 && !multi && !pendingChoice && !pendingFight;
}
void dz_resume_idle() {
    // Choice 804 is walk-away. Avoid submitting any option to a stale choice.
    if (handling_choice() && dz_can_leave_block(last_choice(),current_round(),in_multi_fight(),choice_follows_fight(),fight_follows_choice())) {
        auto_log_warning("Leaving the Trick-or-Treating map before continuing.", "blue");
        visit_url("main.php");
    }
    dz_idle();
}
void dz_need_booth() {
    if (get_clan_id() <= 0 || item_amount($item[Clan VIP Lounge key]) < 1)
        abort("[Don Zombie] Join the intended clan and have your Clan VIP Lounge key in inventory.");
    if (!(get_clan_lounge() contains $item[photo booth sized crate]))
        abort("[Don Zombie] No photo booth detected in your current VIP lounge. Check it in relay.");
}
void dz_list() {
    if (dz_have_list()) return;
    dz_need_booth();
    if (get_property("_photoBoothEquipment").to_int() >= 3)
        abort("[Don Zombie] All 3 prop picks are used. Wait until rollover for a new supply list.");
    if (!cli_execute("photobooth item list") || !dz_have_list())
        abort("[Don Zombie] Could not confirm a supply list. Check the clan photo booth.");
}
void dz_booth() {
    if (dz_done(dz_state())) return;
    dz_need_booth();
    if (!dz_done(dz_state())) dz_list();
    // One early Muscle buff, then reserve the remaining effect picks for -combat.
    if (my_level() < 8 && have_effect($effect[Towering Muscles]) == 0 && get_property("_photoBoothEffects").to_int() == 0)
        if (!cli_execute("photobooth effect tower") || have_effect($effect[Towering Muscles]) == 0)
            abort("[Don Zombie] Towering Muscles did not register. Inspect your booth before resuming.");
    int n = min(3,max(0,3-get_property("_photoBoothEffects").to_int()));
    for (int i=0; i<n; i++) {
        int before = have_effect($effect[Wild and Westy!]);
        if (!cli_execute("photobooth effect wild") || have_effect($effect[Wild and Westy!]) <= before)
            abort("[Don Zombie] Could not confirm Wild and Westy! Check the booth before resuming.");
    }
    // Never use picks on a locked prop or visit a different clan.
    foreach it in $items[fake arrow-through-the-head, astronaut helmet] {
        if (get_property("_photoBoothEquipment").to_int() >= 3) break;
        if (item_amount(it) + equipped_amount(it) > 0) continue;
        if (!cli_execute("photobooth item " + it) || item_amount(it) == 0)
            abort("[Don Zombie] Could not confirm " + it + ". Check the booth in relay.");
    }
}
void dz_boss_prep() {
    dz_idle();
    if (get_auto_attack() != 0) abort("Disable autoattack with autoattack 0 first.");
    dz_need_booth();
    dz_list();
    if (weapon_hands(equipped_item($slot[weapon])) > 1 && !equip($slot[weapon],$item[none]))
        abort("Change to a one-handed weapon.");
    if (!dz_armed()) equip($slot[off-hand],$item[photo booth supply list]);
    if (!dz_armed()) abort("Equip the supply list in your off-hand.");
    set_property("donZ_prepClan",get_clan_id());
    auto_log_info("List equipped for " + get_clan_name() + ". Check your weapon. Start the fight manually and use don_zombie check before attacking.", "blue");
}
void dz_manual_check() {
    if (current_round() < 1 || !dz_armed()) abort("Need an active target fight and the list equipped.");
    int id = last_monster().id;
    if (id != 1220 && id != 698 && id != 1389 && id != -86) abort("Use only on the deputy, Mayor Ghost or Chester.");
    int clan = get_property("donZ_prepClan").to_int();
    if (id == 1220 && dz_current()) clan = get_property("donZ_clan").to_int();
    if (clan <= 0 || get_clan_id() != clan) abort("The current clan does not match your prep. Check in relay.");
    if (!combat_skill_available($skill[Check for photo booth supplies])) abort("The supply skill is unavailable or was already used.");
    string page = use_skill($skill[Check for photo booth supplies]);
    string t = dz_plain(page);
    if (dz_enough(t)) auto_log_info("This prop is already unlocked.", "green");
    else if (dz_receipt(t,"pistol") || dz_receipt(t,"badge") || dz_receipt(t,"moustache")) auto_log_info("Supply receipt confirmed.", "green");
    else if (dz_primed(t)) auto_log_info("Supply check registered. Win in relay and look for the clan supplies message.", "blue");
    else abort("Could not verify the check. Inspect the fight in relay.");
}
void dz_pistol_config(string action) {
    if (action == "donated") {
        if (!dz_softcore_zombie()) abort("[Don Zombie] Declare a donation during a Softcore Zombie Slayer run.");
        dz_idle();
        set_property("_donZ_manualPistolScope",dz_pistol_scope());
        set_property("_manualPistolDonation",true);
    } else if (action == "off") {
        dz_clear_manual_pistol();
    }
    string note = dz_pistol_note();
    if (note != "") note += " | saved state " + dz_saved_pistol();
    auto_log_info("Pistol " + dz_state() + note, "blue");
}
void dz_start(boolean waive) {
    if (my_path() != $path[Zombie Slayer] || my_class() != $class[Zombie Master] || in_hardcore() || get_property("kingLiberated").to_boolean())
        abort("[Don Zombie] Start a Softcore Zombie Slayer ascension first.");
    if (get_auto_attack() != 0) abort("Use autoattack 0 first. An autoattack can kill the deputy before the check.");
    if (get_property("auto_turbo").to_boolean()) abort("Use set auto_turbo = false before using this route.");
    if (waive) dz_idle();
    else dz_resume_idle();
    if (!waive && !dz_done(dz_state())) dz_need_booth();
    if (!dz_current()) {
        set_property("donZ_hunter",0);
        set_property("donZ_hunterTurn",0);
        set_property("donZ_pistol","waiting");
        set_property("donZ_turn",0);
        set_property("donZ_clan",get_clan_id());
        set_property("donZ_run",dz_run_key());
    }
    if (waive && !dz_done(dz_state())) dz_record("waived");
    dz_guard();
    if (!dz_done(dz_state())) dz_list();
    auto_log_info("Run " + dz_run_key() + " | " + get_clan_name() + " | pistol " + dz_state() + " | " + pulls_remaining() + " pulls" + dz_pistol_note(), "blue");
}
item [int] dz_openers() {
    item [int] order;
    order[0]=$item[mafia thumb ring];
    order[1]=$item[replica bat-oomerang];
    order[2]=$item[etched hourglass];
    order[3]=$item[Buddy Bjorn];
    return order;
}
boolean dz_has_pull(item it) {
    if (storage_amount(it) < 1 || !is_unrestricted(it) || item_amount(it)+equipped_amount(it)>0) return false;
    return !contains_text(","+get_property("_roninStoragePulls")+",",","+it.to_int()+",");
}
// The total adventure counter includes turns gained from overdrinking.
string dz_organ_line(int turns, int full, int stomach, int drunk, int liver) {
    string line = "Adventures " + turns + " | fullness " + full + "/" + stomach +
        " | drunkenness " + drunk + "/" + liver;
    if (drunk > liver) return line + " | overdrunk by " + (drunk - liver) + ", regular questing blocked";
    return line + (drunk == liver ? " | at the drinking limit" : " | below the drinking limit");
}
void dz_organ_status() {
    if (my_path() != $path[Zombie Slayer]) return;
    auto_log_info(dz_organ_line(my_adventures(), my_fullness(), fullness_limit(),
        my_inebriety(), inebriety_limit()), my_inebriety() > inebriety_limit() ? "red" : "blue");
}
void dz_war_status();
void dz_quest_status();
void dz_status() {
    auto_log_info("Don Zombie 1.4.15  |  Softcore Zombie Slayer + clan photo booth", "blue");
    auto_log_info(my_name() + " | " + my_path() + " | level " + my_level() + " | day " + my_daycount() + " | turns " + my_turncount() + (my_path() == $path[Zombie Slayer] ? "" : " | adventures " + my_adventures()));
    if (my_id().to_int() > 0) auto_log_info("Clan " + get_clan_name() + " (#" + get_clan_id() + ") | autoattack " + get_auto_attack() + " | pulls " + pulls_remaining());
    dz_organ_status();
    dz_quest_status();
    dz_war_status();
    dz_rift_status();
    dz_cod_status();
    dz_heart_config("");
    dz_petasus_config("");
    dz_bath_status();
    dz_train_status();
    dz_bells_status();
    auto_log_info("Props used " + get_property("_photoBoothEquipment").to_int() + "/3 | effects used " + get_property("_photoBoothEffects").to_int() + "/3 | list " + (dz_armed() ? "equipped" : (dz_have_list() ? "in inventory" : "absent")));
    dz_pistol_config("");
    if (dz_current()) {
        auto_log_info("Pinned clan #" + get_property("donZ_clan") + " | saved state last changed at turn " + get_property("donZ_turn"));
        int h = get_property("donZ_hunter").to_int();
        if (h > 0) auto_log_info("Highest observed hunter = " + (1212+h).to_monster() + " at turn " + get_property("donZ_hunterTurn"));
        if (h == 7 && my_level() >= 8 && !dz_done(dz_state())) auto_log_warning("The deputy is next in sequence. Keep the list equipped in wandering zones.", "blue");
    } else if (!dz_done(dz_state())) auto_log_warning("No local record for this ascension. Start before the deputy encounter.");
    auto_log_info("Opening candidates in storage, in priority order (up to three on day one)");
    foreach i,it in dz_openers() if (dz_has_pull(it)) auto_log_info("  " + it);
    auto_log_info("Quest stock in Hagnk's. The route checks needs as you play.");
    foreach it in $items[smut orc keepsake box, pick-o-matic lockpicks, ring of detect boring doors, eleven-foot pole, goat cheese, wet stew, stunt nuts, bird rib, lion oil, drum machine, killing jar, stone wool, book of matches, mohawk wig, star chart]
        auto_log_info("  " + it + " = " + storage_amount(it));
    auto_log_info("don_zombie run  |  don_zombie run pm  |  don_zombie help");
}
void dz_help() {
    auto_log_info("don_zombie status  -  current character, booth, pulls and progress");
    auto_log_info("don_zombie run [sc|tt|pm|sa|db|at]  -  run or resume. No class code leaves the prism to you.");
    auto_log_info("don_zombie finish pm  -  prism or choice 602 only. Substitute the desired class code.");
    auto_log_info("don_zombie prep [items|pool|cold|init] [sim]  -  aftercore Codpiece setup and checks. Add sim to preview.");
    auto_log_info("don_zombie prep raid  /  don_zombie check  -  equip a list before a raid, then check an open eligible fight.");
    auto_log_info("don_zombie retry  -  after a confirmed escape or loss, re-arm this ascension. No adventures.");
    auto_log_info("don_zombie pistol [donated|off]  -  show, declare or clear a manual donation. Expires at rollover or ascension.");
    auto_log_info("don_zombie waive  -  permanently skip the remaining pistol check this ascension. No adventures.");
    auto_log_info("don_zombie bells [auto|off]  -  show or set the Hell's Bell Choir fallback for Muscle. Default auto.");
    auto_log_info("don_zombie train [auto|brains|stock|off]  -  show or set the Diner plan.");
    auto_log_info("don_zombie heartstone [on|off]  -  maintain Ultraheart and Best Pals, save LUCK for clover requests. Default on.");
    auto_log_info("don_zombie petasus [on|off]  -  prefer an on-hand Pegasus petasus while adventuring. Default on.");
    auto_log_info("don_zombie ml [auto|off|0-5]  -  show or set the daily Blood Bath limit. Default 3.");
    auto_log_info("don_zombie rift  -  show Rufus and entrance. Add free to attempt free fights now with your current gear.");
    auto_log_info("don_zombie test  -  offline tests only");
}
