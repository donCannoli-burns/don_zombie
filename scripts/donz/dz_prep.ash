// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Inspect Mafia's five real socket slots and verify the same state in choice
// 1588. Never ask retrieve_item or the maximizer to obtain a gem.
boolean dz_cod_page(string page) {
    boolean [int] seen;
    matcher fields = create_matcher('name="which" value="([1-5])" /><select name="iid"[^>]*>(.*?)</select>',page);
    while (find(fields)) {
        int i = to_int(group(fields,1));
        if (seen[i]) return false;
        seen[i] = true;
        matcher selected = create_matcher('<option selected[^>]*value="([0-9]+)"',group(fields,2));
        item actual = $item[none];
        if (find(selected)) {
            int id = to_int(group(selected,1));
            actual = to_item(id);
            if (id != 0 && actual == $item[none]) return false;
            if (find(selected)) return false;
        } else if (contains_text(group(fields,2), " selected")) return false;
        if (actual != equipped_item(dz_socket(i))) return false;
    }
    return count(seen) == 5;
}
boolean dz_can_prep() {
    return my_id().to_int() > 0 && get_property("kingLiberated").to_boolean() && can_interact() &&
        current_round()==0 && !in_multi_fight() && !choice_follows_fight() && !fight_follows_choice();
}
boolean dz_in_decorator() {
    return dz_can_prep() && dz_cod_available() && handling_choice() && last_choice()==1588;
}
boolean dz_socket_change(int i, item oldGem, item newGem) {
    // Mafia can leave this walk-away choice during its inventory refresh.
    // Reopen and recheck the live form before sending another edit.
    if (!handling_choice() && dz_can_prep() && dz_cod_available()) {
        string live = visit_url("inventory.php?action=docodpiece");
        if (!dz_cod_page(live)) return false;
    }
    if (!dz_in_decorator() || i < 1 || i > 5 || equipped_item(dz_socket(i)) != oldGem) return false;
    boolean removing = newGem == $item[none];
    if (dz_separate(newGem)) return false;
    if (removing && oldGem == $item[none]) return false;
    if (!removing && oldGem != $item[none]) return false;
    item tracked = removing ? oldGem : newGem;
    int before = item_amount(tracked);
    if (!removing && before < 1) return false;
    string action = removing ? "2&which="+i : "1&which="+i+"&iid="+newGem.to_int();
    string page = visit_url("choice.php?whichchoice=1588&option="+action+"&pwd",true,true);
    return dz_can_prep() && (!handling_choice() || last_choice()==1588) &&
        dz_cod_page(page) && equipped_item(dz_socket(i)) == newGem &&
        item_amount(tracked) == before + (removing ? 1 : -1);
}
void dz_check_plan(item [int] plan) {
    foreach i,it in plan {
        if (it == $item[none]) continue;
        if (dz_separate(it) || dz_copies(plan,it) > item_amount(it)+dz_copies(dz_mounted(),it))
            abort("[Don Zombie] Missing stock for " + it + ". Reload inventory and run prep sim.");
    }
}
void dz_apply_cod(item [int] plan) {
    dz_check_plan(plan);
    foreach i,it in plan {
        item old = equipped_item(dz_socket(i));
        if (old == it) continue;
        if (it != $item[none] && item_amount(it) < 1)
            abort("[Don Zombie] Stock changed. Check slot " + i + " and rerun prep sim.");
        if (old != $item[none] && !dz_socket_change(i,old,$item[none]))
            abort("[Don Zombie] Unverified removal from slot " + i + ". Inspect the Codpiece before resuming.");
        if (it != $item[none] && !dz_socket_change(i,$item[none],it))
            abort("[Don Zombie] Unverified insertion in slot " + i + ". Check inventory and the Codpiece before resuming.");
    }
    foreach i,it in plan if (equipped_item(dz_socket(i)) != it) abort("[Don Zombie] Final Codpiece check failed.");
}
int dz_on_hand(item it) {
    return item_amount(it) + equipped_amount(it) + storage_amount(it);
}
void dz_preflight() {
    auto_log_info("Softcore Zombie Slayer | pre-ascension checks", "blue");
    int clan = get_clan_id();
    boolean key = item_amount($item[Clan VIP Lounge key]) > 0;
    auto_log_info("Sheriff | " + (clan > 0 ? get_clan_name()+" (#"+clan+")" : "no clan") +
        " | VIP key " + (key ? "yes" : "missing") + " | prop picks used today " + get_property("_photoBoothEquipment").to_int()+"/3");
    if (clan > 0 && key) auto_log_info("Photo booth | " + ((get_clan_lounge() contains $item[photo booth sized crate]) ? "installed" : "not detected"));
    dz_heart_config("");
    dz_petasus_config("");
    dz_bells_status();
    auto_log_info("Workshed | " + get_workshed() + " | train mode " + dz_train_mode() + " | Blood Bath cap " + dz_bath_limit(get_property("donZ_bczMaxCasts")) + "/day");
    foreach gem in $items[blood cubic zirconia,Peridot of Peril,Heartstone] {
        boolean mounted = auto_isInEternityCodpiece(gem);
        auto_log_info("Automatic pull | " + gem + " | " + (mounted ? "socketed, scheduled for removal" : (dz_on_hand(gem)>0 ? "owned" : "not detected")));
    }
    int candidates = 0;
    foreach i,it in dz_openers() {
        if (dz_on_hand(it) < 1 || candidates >= 3) continue;
        candidates++;
        auto_log_info("Projected opener " + candidates + " | " + it);
    }
    auto_log_info("Opening pull candidates " + candidates + "/3 | separate bridge box " + dz_on_hand($item[smut orc keepsake box]) +
        " | final eligibility checked after ascension");
    if (get_auto_attack() != 0) auto_log_warning("Before running use autoattack 0.", "red");
    if (get_property("auto_turbo").to_boolean()) auto_log_warning("Before running use set auto_turbo = false.", "red");
}
void dz_cod_sim(item [int] plan, boolean preview) {
    if (!dz_cod_available()) return;
    auto_log_info((preview ? "Planned" : "Verified") + " Codpiece | " + dz_cod_stats(plan), "blue");
    if (!can_equip($item[The Eternity Codpiece])) {
        auto_log_warning("Equipment simulation skipped. The Codpiece must be available and wearable.", "red");
        return;
    }
    // Scope 0 with the string filter is SPECULATE_INVENTORY. Only consider
    // accessories. Never run the returned commands or apply suggestions.
    string expr = "item, +acc1, +acc2, +acc3, +equip The Eternity Codpiece, -tie";
    boolean seen = have_equipped($item[The Eternity Codpiece]);
    foreach i,rec in maximize(expr,0,0,0,"equip") if (rec.item == $item[The Eternity Codpiece]) seen = true;
    if (!seen) {
        auto_log_warning("Mafia could not verify the Codpiece in its accessory simulation. Check the current gear restrictions.", "red");
        return;
    }
    auto_log_info("Accessory sim with current sockets | Item Drop " + simValue("Item Drop") + "% | Initiative " +
        simValue("Initiative") + "% | Cold Resistance " + simValue("Cold Resistance") + " | Pool Skill " + simValue("Pool Skill"));
    auto_log_info("Current character and effects only. The projected socket bonuses above are independent of aftercore gear.");
}
void dz_prep(string profile, boolean preview) {
    if (my_id().to_int() <= 0) { auto_log_error("Log in before preparing a run."); return; }
    dz_idle();
    if (!preview && !dz_can_prep()) abort("[Don Zombie] Codpiece changes require aftercore with the king freed. Use don_zombie prep sim to inspect.");
    boolean apply = !preview && dz_cod_available();
    item [int] plan;
    try {
        if (apply) {
            string page = visit_url("inventory.php?action=docodpiece");
            if (!dz_in_decorator() || !dz_cod_page(page)) abort("[Don Zombie] Could not verify all five sockets in choice 1588. No changes requested.");
        }
        item [int] current = dz_mounted();
        plan = dz_plan_cod(profile,current,get_inventory());
        auto_log_info("Codpiece | " + profile + (apply ? " | loading" : " | preview"),"blue");
        for i from 1 to 5 auto_log_info("  " + i + "  " + current[i] + (current[i]==plan[i] ? " (keep)" : " -> "+plan[i]));
        int shortItems = max(0,(profile=="items" ? 5 : 3) - dz_copies(plan,$item[massive gemstone]));
        int shortMix = profile=="items" ? 0 : max(0,2 - dz_copies(plan,dz_mix(profile)));
        if (shortItems > 0 || shortMix > 0) {
            if (shortItems > 0) auto_log_warning("Short by " + shortItems + " x massive gemstone.", "red");
            if (shortMix > 0) auto_log_warning("Short by " + shortMix + " x " + dz_mix(profile) + ".", "red");
            auto_log_warning("Using available substitutes or keeping spare gems. Check the five slots above.", "red");
        }
        if (apply) dz_apply_cod(plan);
    } finally {
        if (apply && handling_choice() && last_choice()==1588) visit_url("main.php");
    }
    dz_idle();
    if (!dz_cod_available()) auto_log_warning("No Eternity Codpiece available. Nothing was loaded.", "red");
    dz_preflight();
    dz_cod_sim(plan,!apply);
    auto_log_info("No ascension started. Ascend manually when ready, then run don_zombie status.");
}
