// Don Zombie 1.1 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath and prism controls.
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
    dz_expect($skill[BCZ: Blood Bath].to_int() == 7574 && $effect[Bloodbathed].to_int() == 3042, "BCZ IDs");
    dz_expect(dz_bath_bonus(8) == 40 && dz_bath_bonus(15) == 75 && dz_bath_bonus(20) == 75, "ML scales and caps");
    dz_expect(dz_bath_cost(0) == 11 && dz_bath_cost(1) == 23 && dz_bath_cost(2) == 37, "early cost");
    dz_expect(dz_bath_cost(3) == 110 && dz_bath_cost(4) == 230 && dz_bath_cost(5) == -1, "expensive tier");
    dz_expect(dz_bath_limit("") == 3 && dz_bath_limit("5") == 5 && dz_bath_limit("9") == 0, "BCZ settings");
    dz_expect(dz_bath_reason(8,0,3,12,0,60,100,false) == "", "exact ML cap");
    dz_expect(dz_bath_reason(8,0,3,12,0,61,100,false) == "ML limit", "over cap");
    dz_expect(dz_bath_reason(8,0,3,12,0,-50,0,false) == "ML limit", "zero cap");
    dz_expect(dz_bath_reason(8,0,3,11,0,0,100,false) == "protect current level", "avoid losing level");
    dz_expect(dz_bath_reason(8,0,3,12,1,0,100,false) == "already active", "do not extend");
    dz_expect(dz_bath_reason(8,0,3,12,0,0,100,true) == "noncombat priority", "skip noncombat");
    dz_expect(dz_bath_reason(8,0,0,12,0,0,100,false) == "disabled", "off");
    dz_expect(dz_bath_reason(8,-1,3,12,0,0,100,false) == "unknown cast count", "invalid counter");
    dz_expect(dz_bath_reason(10,3,3,500,0,0,100,false) == "daily limit", "default budget");
    dz_expect(dz_bath_reason(9,3,5,500,0,0,100,false) == "wait for level 10", "no expensive cast early");
    dz_expect(dz_bath_reason(10,4,5,231,0,0,100,false) == "", "optional fifth cast");
    dz_expect(dz_bath_confirmed(0,1,30) && !dz_bath_confirmed(0,0,30) && !dz_bath_confirmed(0,1,0), "BCZ receipt");
    print("[Don Zombie] PASS. All 37 offline checks passed.", "green");
}
