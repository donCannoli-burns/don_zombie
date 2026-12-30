// Don Zombie 1.0 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks and prism controls.
// Pure tests. No requests, writes, equipment changes or adventures.
void dz_expect(boolean pass, string test) {
    if (!pass) abort("[Don Zombie] Test failed: " + test);
}
void dz_tests() {
    string win = "<!--WINWINWIN-->";
    string found = "Yay! You found those <b>Sheriff pistol</b> supplies for the clan photo booth!";
    dz_expect(dz_next("requested","start scrounging supplies for your clan photo booth") == "primed", "check acknowledged");
    dz_expect(dz_next("requested","nothing happened") == "requested","unknown check");
    dz_expect(dz_next("requested","already gathered enough supplies from this foe") == "unlocked","already unlocked");
    dz_expect(dz_next("primed",win+found) == "donated","final message");
    dz_expect(dz_next("requested",found+win) == "donated","same-round kill");
    dz_expect(dz_next("primed",found) != "donated","receipt without victory");
    dz_expect(dz_next("primed",win+"hunter brain") == "unverified","kill alone");
    dz_expect(dz_next("primed",win+replace_string(found,"pistol","badge")) == "unverified","wrong prop");
    dz_expect(dz_next("primed","<!--LOSELOSELOSE-->") == "waiting","lost fight");
    dz_expect(dz_next("donated",win) == "donated","duplicate event");
    dz_expect(dz_hunter_level(1213) == 0 && dz_hunter_level(1219) == 7 && dz_hunter_level(1220) == 8 && dz_hunter_level(1221) == 9,"hunter IDs");
    dz_expect(!dz_window(7,true,"waiting") && dz_window(8,true,"waiting") && dz_window(11,true,"waiting"),"level window");
    dz_expect(!dz_window(10,false,"waiting") && !dz_window(8,true,"donated") && !dz_window(9,true,"unlocked"),"release off-hand");
    dz_expect($location[Noob Cave].wanderers && !$location[The Dire Warren].wanderers,"zone flags");
    dz_expect($skill[Check for photo booth supplies].to_int() == 7533 && $item[photo booth supply list].to_int() == 11671,"Mafia IDs");
    string [int] choices;
    choices[1] = "Continue...";
    dz_expect(dz_class_option(choices,"Pastamancer") == 1,"story");
    choices[1] = "A Seal Clubber";
    choices[3] = "A Pastamancer";
    dz_expect(dz_class_option(choices,dz_class_name("pm")) == 3,"class");
    dz_expect(dz_class_option(choices,"Turtle Tamer") == 0 && dz_class_option(choices,"") == 0,"unknown class");
    choices[4] = "A Pastamancer";
    dz_expect(dz_class_option(choices,"Pastamancer") == 0,"ambiguous class");
    dz_expect(dz_class_name("wrong") == "" && count(dz_openers()) == 4,"configuration");
    print("[Don Zombie] PASS. All 20 offline checks passed.", "green");
}
