// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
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
    string doubled = dz_train_layout(true,true,true,true,8);
    dz_expect(dz_train_valid(doubled) && contains_text(doubled,"coal_hopper,trackside_diner"),"double the diner");
    dz_expect(contains_text(doubled,"ore_hopper,water_bridge") && contains_text(doubled,"logging_mill"),"quest stations");
    dz_expect(dz_train_id("coal_hopper") == 8 && dz_train_id("trackside_diner") == 19,"train piece IDs");
    dz_expect(!dz_train_valid(replace_string(doubled,"ore_hopper","meat_mine")) && !dz_train_valid("unknown"),"reject malformed layouts");
    dz_expect(dz_train_wait(0,-40)==0 && dz_train_wait(3,3)==40 && dz_train_wait(42,3)==1 && dz_train_wait(43,3)==0,"configuration cooldown");
    dz_expect(dz_diner_distance(doubled,0)==4 && dz_diner_distance(doubled,3)==1 && dz_diner_distance(doubled,4)==8,"Diner countdown");
    dz_expect(dz_diner_distance(doubled,11)==1 && dz_diner_distance("",0)==0,"wrapped countdown");
    dz_expect(dz_double_food("auto",4,3) && !dz_double_food("auto",4,4) && !dz_double_food("auto",0,0), "high quality food deficit");
    dz_expect(dz_double_food("brains",0,0) && !dz_double_food("off",3,0),"forced layout");
    dz_expect(contains_text(dz_train_layout(false,true,true,true,10),"coal_hopper,brawn_silo"),"early leveling");
    dz_expect(contains_text(dz_train_layout(false,true,true,true,11),"coal_hopper,logging_mill"),"bridge boost");
    dz_expect(contains_text(dz_train_layout(true,false,false,false,12),"groin_silo,tower_sewage"),"no ore or ML");
    string diner = "Your toy train moves ahead to the <b>Trackside Diner</b>. What a coincidence, the diner is serving more of that food you just found! ";
    dz_expect(dz_diner_amount(diner+"You acquire an item: <b>hunter brain</b>")==1,"single hunter brain");
    dz_expect(dz_diner_amount(diner+"You acquire <b>2 hunter brains</b>")==2,"double hunter brains");
    dz_expect(dz_diner_amount(diner+"You acquire an item: hunter brain (2)")==2,"stacked hunter brains");
    string one = "You acquire an item: <b>hunter brain</b>";
    dz_expect(dz_diner_amount(diner+one+one)==2 && dz_diner_amount(diner+one+win+one)==1,"two Diner tables or one plus a natural drop");
    dz_expect(dz_diner_amount(diner+"You acquire an item: boss brain (2)")==0,"boss brains excluded");
    dz_expect(dz_diner_amount(diner+"You acquire an item: good brain")==0,"regular brains excluded");
    dz_expect(dz_diner_amount(diner+"You acquire an item: toast. You acquire an item: hunter brain")==0,"ordinary drop excluded");
    dz_expect(dz_diner_amount("Your toy train moves ahead to the Trackside Diner. Somebody dropped some food by the tracks. You acquire an item: hunter brain")==0,"fallback excluded");
    dz_expect(dz_diner_amount("You acquire an item: hunter brain")==0,"missing Diner excluded");
    string loot = win + "You acquire an item: <b>hunter brain</b>";
    dz_expect(dz_diner_amount(diner+loot)==0 && dz_hunter_drop(1220,diner+loot),"post-win drop distinct from payout");
    dz_expect(!dz_hunter_drop(1220,diner+"You acquire an item: hunter brain"+win),"opening payout alone cannot queue");
    dz_expect(dz_hunter_drop(1213,loot) && dz_hunter_drop(1227,loot) && !dz_hunter_drop(100,loot),"only hunter drops");
    dz_expect(!dz_hunter_drop(1214,win+"You acquire an item: boss brain") && !dz_hunter_drop(1214,"You acquire an item: hunter brain"),"no boss or unresolved drop");
    string cheese = "You acquire an item: <b>goat cheese</b>";
    dz_expect(dz_other_food(win+cheese) && !dz_other_food(cheese+win),"food after a win versus stolen food");
    dz_expect(!dz_other_food(win+one+"You acquire an item: <b>boss brain</b>You acquire an item: <b>good brain</b>"),"brains do not displace the target");
    boolean aligned = true;
    for pos from 0 to 15 {
        string rotated = dz_coal_next(doubled,pos);
        aligned = aligned && dz_train_valid(rotated) && dz_diner_doubled(rotated) && dz_diner_distance(rotated,pos)==2;
    }
    dz_expect(aligned, "coal then Diner in all eight positions, including wraparound");
    dz_expect(!dz_diner_doubled(dz_train_layout(false,true,true,true,10)), "normal Diner is not doubled");
    dz_expect(dz_food_free($location[The Haunted Gallery]) && !dz_food_free($location[The Goatlet]) && !dz_food_free($location[none]),"known food drops and empty data");
    string [int,string] tasks;
    tasks[0,"auto_earlyRoutingHandling"] = "";
    tasks[1,"L8_trapperQuest"] = "testCondition";
    tasks[2,"L3_tavern"] = "otherCondition";
    tasks[3,"L13_towerAscent"] = "";
    string [int,string] safe = dz_train_tasks(tasks,"protect");
    dz_expect(count(safe)==4 && safe[1,"L3_tavern"]=="otherCondition" && safe[2,"L8_trapperQuest"]=="testCondition","preserve quest conditions and no extra fights");
    dz_expect(dz_train_tasks(tasks,"coal")[1,"L8_trapperQuest"]=="testCondition" && dz_train_tasks(tasks,"")[2,"L3_tavern"]=="otherCondition","coal and normal order");
    item [int] mounted;
    mounted[1] = $item[blood cubic zirconia];
    mounted[2] = $item[Peridot of Peril];
    mounted[3] = $item[Heartstone];
    mounted[4] = $item[massive gemstone];
    mounted[5] = $item[none];
    int [item] bag;
    bag[$item[massive gemstone]] = 4;
    bag[$item[giant pearl]] = 2;
    bag[$item[glacial sapphire]] = 2;
    bag[$item[big bumboozer marble]] = 2;
    item [int] speed = dz_plan_cod("items",mounted,bag);
    dz_expect(dz_copies(speed,$item[massive gemstone])==5 && dz_cod_mod(speed,"Item Drop")==50,"five massive gemstones including one already mounted");
    item [int] billiards = dz_plan_cod("pool",mounted,bag);
    dz_expect(billiards[4] == mounted[4] && dz_cod_mod(billiards,"Item Drop")==30 && dz_cod_mod(billiards,"Pool Skill")==2,"pool preset and socket retention");
    item [int] frost = dz_plan_cod("cold",mounted,bag);
    dz_expect(dz_cod_mod(frost,"Item Drop")==30 && dz_cod_mod(frost,"Cold Resistance")==4,"cold preset");
    item [int] fast = dz_plan_cod("init",mounted,bag);
    dz_expect(dz_cod_mod(fast,"Item Drop")==30 && dz_cod_mod(fast,"Initiative")==22,"initiative preset");
    dz_expect(bag[$item[massive gemstone]]==4 && mounted[1]==$item[blood cubic zirconia],"preview leaves inputs intact");
    int [item] spares;
    spares[$item[blood cubic zirconia]] = 1;
    spares[$item[Peridot of Peril]] = 1;
    spares[$item[Heartstone]] = 1;
    item [int] partial = dz_plan_cod("items",mounted,spares);
    dz_expect(dz_copies(partial,$item[none])==4 && partial[4]==mounted[4],"automatic pulls stay loose even without replacements");
    item [int] again = dz_plan_cod("pool",billiards,spares);
    boolean same = true;
    for i from 1 to 5 if (again[i]!=billiards[i]) same=false;
    dz_expect(same,"repeat prep keeps all matching sockets in place");
    mounted[2]=$item[steely marble];
    spares[$item[giant pearl]]=1;
    partial = dz_plan_cod("items",mounted,spares);
    dz_expect(partial[2]==mounted[2] && dz_copies(partial,$item[giant pearl])==1 && dz_copies(partial,$item[none])==2,"preserve other gems if short");
    string boosted = dz_cod_bonus("1.5item, meat",speed);
    dz_expect(contains_text(boosted,"+1bonus The Eternity Codpiece") && dz_cod_bonus(boosted,speed)==boosted,"one candidate for positive item goals");
    dz_expect(dz_cod_bonus("-item, -5ml, -tie",speed)=="-item, -5ml, -tie","ignore negative goals");
    dz_expect(dz_cod_bonus("item, -equip The Eternity Codpiece",speed)=="item, -equip The Eternity Codpiece","honor exclusions");
    dz_expect(dz_cod_bonus("5cold res",speed)=="5cold res" && contains_text(dz_cod_bonus("5cold res",frost),"bonus"),"consider cold resistance when supported");
    dz_expect(contains_text(dz_cod_bonus("100 init",fast),"bonus") && contains_text(dz_cod_bonus("250pool skill",billiards),"bonus"),"initiative and pool candidates");
    dz_expect(!dz_cod_page("no sockets"),"reject missing socket forms");
    // The Arena is reachable initially on the frat side. The other initial
    // tasks (junkyard and lighthouse) were complete at 1,319 flyer ML.
    dz_expect(dz_arena_only("fratboy",0,31,6) && dz_flyer_try(1319,true,0),"turn 399 Arena stall");
    dz_expect(!dz_arena_only("fratboy",0,31,2) && !dz_arena_only("fratboy",0,31,4),"let lighthouse and junkyard go first");
    dz_expect(dz_arena_only("fratboy",63,31,6) && !dz_arena_only("fratboy",64,31,6),"respect orchard unlock");
    dz_expect(dz_arena_only("fratboy",191,31,14) && !dz_arena_only("fratboy",192,31,14),"respect nuns unlock");
    dz_expect(dz_arena_only("fratboy",457,63,30) && !dz_arena_only("fratboy",458,63,30),"respect planned farm");
    dz_expect(!dz_arena_only("hippy",457,63,31) && dz_arena_only("hippy",458,63,31),"hippy Arena unlock");
    dz_expect(!dz_arena_only("fratboy",0,6,6) && !dz_arena_only("fratboy",0,31,7),"skipped and completed Arena");
    dz_expect(!dz_arena_only("fratboy",1000,31,30) && !dz_arena_only("unknown",0,31,6),"no boss or unknown-side override");
    dz_expect(dz_war_flyer("fratboy")==$item[rock band flyers] && dz_war_flyer("hippy")==$item[jam band flyers],"correct band per uniform");
    dz_expect(dz_flyer_try(9999,true,1) && !dz_flyer_try(10000,true,0),"leave turn-in to the war quest");
    dz_expect(!dz_flyer_try(1319,false,0) && !dz_flyer_try(1319,true,2),"missing flyers and stalled flyer attempts");
    print("[Don Zombie] PASS. All 94 offline checks passed.", "green");
}
