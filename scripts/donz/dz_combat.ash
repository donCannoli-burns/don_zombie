// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
import <autoscend/combat/auto_combat_header.ash>					//header file for combat
import <autoscend/combat/auto_combat_util.ash>						//combat utilities
import <autoscend/combat/auto_combat_default_stage1.ash>			//default stage 1 = 1st round actions
import <autoscend/combat/auto_combat_default_stage2.ash>			//default stage 2 = enders
import <autoscend/combat/auto_combat_default_stage3.ash>			//default stage 3 = debuff
import <autoscend/combat/auto_combat_default_stage4.ash>			//default stage 4 = prekill actions
import <autoscend/combat/auto_combat_default_stage5.ash>			//default stage 5 = kill
import <autoscend/combat/auto_combat_adventurer_meats_world.ash>	//path = adventurer_meats_world
import <autoscend/combat/auto_combat_awol.ash>						//path = avatar of west of loathing
import <autoscend/combat/auto_combat_bees_hate_you.ash>				//path = bees hate you
import <autoscend/combat/auto_combat_fall_of_the_dinosaurs.ash>		//path = fall of the dinosaurs
import <autoscend/combat/auto_combat_heavy_rains.ash>				//path = heavy rains
import <autoscend/combat/auto_combat_dark_gyffte.ash>				//path = dark gyffte
import <autoscend/combat/auto_combat_disguises_delimit.ash>			//path = disguises delimit
import <autoscend/combat/auto_combat_ed.ash>						//path = actually ed the undying
import <autoscend/combat/auto_combat_gelatinous_noob.ash>			//path = gelatinous noob
import <autoscend/combat/auto_combat_kingdom_of_exploathing.ash>	//path = kingdom of exploathing
import <autoscend/combat/auto_combat_license_to_adventure.ash>		//path = license to adventure
import <autoscend/combat/auto_combat_ocrs.ash>						//path = one crazy random summer
import <autoscend/combat/auto_combat_pete.ash>						//path = avatar of sneaky pete
import <autoscend/combat/auto_combat_plumber.ash>					//path = path of the plumber
import <autoscend/combat/auto_combat_the_source.ash>				//path = the source
import <autoscend/combat/auto_combat_wereprofessor.ash>				//path = wereprofessor
import <autoscend/combat/auto_combat_wildfire.ash>					//path = wildfire
import <autoscend/combat/auto_combat_you_robot.ash>					//path = you, robot
import <autoscend/combat/auto_combat_zombie_slayer.ash>				//path = zombie slayer
import <autoscend/combat/auto_combat_quest.ash>						//quest specific handling
import <autoscend/combat/auto_combat_mr2012.ash>					//2012 iotm and ioty handling

//	Advance combat round, nothing happens.
//	/goto fight.php?action=useitem&whichitem=1

void auto_combatInitialize(int round, monster enemy, string text)
{
	//reset settings for combat at the start of every combat
	if(round != 0)	//Yes round 0, really.
	{
		return;
	}

	switch(enemy)
	{
		case $monster[Government Agent]:
			set_property("_portscanPending", false);
			stop_counter("portscan.edu");
			break;
		case $monster[possessed wine rack]:
			set_property("auto_wineracksencountered", get_property("auto_wineracksencountered").to_int() + 1);
			break;
		case $monster[cabinet of Dr. Limpieza]:
			set_property("auto_cabinetsencountered", get_property("auto_cabinetsencountered").to_int() + 1);
			break;
		case $monster[junksprite bender]:
		case $monster[junksprite melter]:
		case $monster[junksprite sharpener]:
			set_property("auto_junkspritesencountered", get_property("auto_junkspritesencountered").to_int() + 1);
			break;
	}

	remove_property("_auto_combatState");
	remove_property("auto_funCombatHandler");				//ocrs specific tracker
	remove_property("auto_funPrefix");						//ocrs specific tracker
	set_property("auto_combatHandlerThunderBird", "0");
	set_property("_auto_combatTracker_MortarRound", -1);		//tracks which round we used Stuffed Mortar Shell in.
	
	//log some important info.
	//some stuff is redundant to the pre_adventure function print_footer() so it will not be logged here
	string tolog = "auto_combat initialized fighting [" +enemy+
	"]: atk = " +monster_attack()+
	". def = " +monster_defense()+
	". HP = " +monster_hp()+
	". LA = " +monster_level_adjustment();
	if(in_wildfire())
	{
		tolog += ". fire = " +my_location().fire_level;
	}
	auto_log_info(tolog, "blue");
}

string auto_combatHandler(int round, monster enemy, string text)
{
    if (auto_isShadowRiftMonster(enemy))
        abort("[Don Zombie] Unexpected Rift enemy " + enemy + ". Finish in relay. No automatic Bilious Burst.");
	if(round > defaultRoundLimit() && !($monsters[The Man, The Big Wisniewski] contains enemy))	//war bosses can go to round 50
	{
		if (canUse($skill[Implode Universe]))
		{
			return useSkill($skill[Implode Universe], true);
		}
		abort("Some sort of problem occurred, it is past round "+defaultRoundLimit()+" but we are still in non-gremlin combat...");
	}

	if(round > 45)
	{
		abort("Some sort of problem occurred, it is past round 45 but we are still in a combat with a war boss...");
	}

	auto_combatInitialize(round, enemy, text);		//reset properties on round 0 of a new combat
	string retval;
	boolean blocked = contains_text(text, "(STUN RESISTED)");
	set_property("auto_combatHP", my_hp());
	set_property("auto_diag_round", round);
    if (round > 0 && combat_status_check("(dzFinish)"))
        abort("[Don Zombie] The last attack did not finish " + enemy + ". Check HP and finish in relay.");
    // The deputy must be checked BEFORE the combat directive, pickpocket, free kills or damage.
    if (enemy.id == 1220 && !dz_done(dz_state())) {
        if (!dz_current() || get_auto_attack() != 0 || get_clan_id() != get_property("donZ_clan").to_int() || get_clan_id() <= 0)
            abort("[Don Zombie] Unsafe deputy fight. Check clan and autoattack in relay.");
        if (dz_state() == "waiting") {
            if (!dz_armed() || !combat_skill_available($skill[Check for photo booth supplies]))
                abort("[Don Zombie] No supply skill! Do not kill the deputy. Run away in relay and equip the list before the rematch.");
            set_property("auto_combatDirective","");
            dz_record("requested");
            return useSkill($skill[Check for photo booth supplies],true);
        }
        if (dz_state() == "requested") dz_record(dz_next("requested", text));
        if (dz_state() != "primed" && dz_state() != "unlocked")
            abort("[Don Zombie] Supply check unconfirmed. Combat left open in relay.");
    }
    if (enemy.id >= 1214 && enemy.id <= 1220) {
        // Win every link in the hunter chain. Skip copying, banishing, replacing and escaping.
        set_property("auto_combatDirective","");
        if (round > 23 || my_hp() <= 0) abort("[Don Zombie] Hunter combat needs manual attention.");
        if (round == 0 && enemy.id != 1220 && zombieSlayer_canInfect(enemy) && canUse($skill[Infectious Bite]) && canSurvive(4.0))
            return useSkill($skill[Infectious Bite]);
        string kill = auto_combatDefaultStage5(round, enemy, text);
        if (kill == "") abort("[Don Zombie] No reliable hunter attack. Finish in relay.");
        return kill;
    }
    if (dz_grove_club && round == 0 && my_location() == $location[Whitey's Grove] &&
        get_property("auto_combatDirective") == "" && have_equipped($item[legendary seal-clubbing club]) &&
        get_property("_clubEmBattlefieldUsed").to_int() < 5 && combat_skill_available($skill[Club 'Em Across the Battlefield]) &&
        canUse($skill[Club 'Em Across the Battlefield],true)) {
        monster target = dz_grove_victim(enemy,item_amount($item[bird rib]) > 0,item_amount($item[lion oil]) > 0);
        if (target != $monster[none]) {
            set_property("choiceAdventure1589","1&victim=" + target.id);
            return useSkill($skill[Club 'Em Across the Battlefield],true);
        }
    }


	if(in_ocrs())
	{
		enemy = ocrs_combat_helper(text);
		enemy = last_monster();
	}

	if(in_awol())
	{
		awol_combat_helper(text);
	}

	if(in_pokefam())
	{
		if(git_exists("Ezandora-Helix-Fossil"))
		{
		auto_log_info("Combat via Ezandora:", "green");
		boolean ignore = cli_execute("Pocket Familiars");
		return "";		//does not matter what it returns here. the cli_execute above does the entire combat
		}
	}

	//If in Avant Guard, want to make sure the enemy is set correctly to the bodyguard
	//If waffle has been used ignore and just use enemy as set in combat handler
	if(in_avantGuard() && ag_is_bodyguard() && get_property("_auto_combatState") != "(it11311)")
	{
		enemy = to_monster(substring(get_property("lastEncounter"), 0, index_of(get_property("lastEncounter"), " acting as")));
	}
	
	disguises_combat_helper(round, enemy, text);		//disguise delimit mask identification
	fotd_combat_helper();				//fall of the dinosaurs dino identification

	if(get_property("auto_combatDirective") != "")
	{
		string[int] actions = split_string(get_property("auto_combatDirective"), ";");
		int idx = 0;
		if(round == 0)
		{
			if(actions[0] != "start")
			{
				set_property("auto_combatDirective", "");
				idx = -1;
			}
			else
			{
				idx = 1;
			}
		}
		if(idx >= 0)
		{
			string doThis = actions[idx];
			while(contains_text(doThis, "(") && contains_text(doThis, ")") && (idx < count(actions)))
			{
				combat_status_add(doThis);
				idx++;
				if(idx >= count(actions))
				{
					break;
				}
				doThis = actions[idx];
			}
			string restore = "";
			for(int i=idx+1; i<count(actions); i++)
			{
				restore += actions[i];
				if((i+1) < count(actions))
				{
					restore += ";";
				}
			}
			set_property("auto_combatDirective", restore);
			if(idx < count(actions))
			{
				return doThis;
			}
		}
	}
	
	// stage 1 = 1st round actions: puzzle boss, pickpocket, duplicate, things that are only allowed if they are the first action you take.
	retval = auto_combatDefaultStage1(round, enemy, text);
	if(retval != "") return retval;
	
	// stage 3 = debuff: delevel, stun, curse, damage over time
	retval = auto_combatDefaultStage3(round, enemy, text);
	if(retval != "") return retval;
	
	// stage 4 = prekill. copy, sing along, flyer and other things that need to be done after delevel but before killing
	retval = auto_combatDefaultStage4(round, enemy, text);
	if(retval != "") return retval;

	// stage 2 = enders: escape, replace, instakill, yellowray and other actions that instantly end combat
	// WHY THE ACTUAL FUCK WAS THIS BEFORE STAGES 3 AND 4? WHO IN THEIR RIGHT MIND THOUGHT DOING THINGS WHICH END COMBAT SHOULD HAPPEN BEFORE ANYTHING ELSE?
	retval = auto_combatDefaultStage2(round, enemy, text);
	if(retval != "") return retval;

	// stage 5 = kill
    boolean track = dz_current() && in_zombieSlayer() && my_hp() > 0 && my_hp() * 10 < my_maxhp() * 6 &&
        round < defaultRoundLimit() && my_location() != $location[The Slime Tube] && dz_ordinary_target(enemy);
    if (track && my_hp() * 10 < my_maxhp() * 3 &&
        dz_close_finish(get_property("_auto_combatState"),get_property("_lastCombatActions"),enemy.id,round,monster_hp()) &&
        !canSurvive(2.5)) {
        combat_status_add("dzFinish");
        print("[Don Zombie] One last attack against " + enemy + " at " + monster_hp() + " estimated HP.", "blue");
        return "attack with weapon";
    }
    retval = auto_combatDefaultStage5(round, enemy, text);
    if (track && retval == "attack with weapon" && monster_hp() > 0)
        combat_status_add("dzSwing:" + enemy.id + ":" + round + ":" + monster_hp());
	if(retval != "") return retval;
	
	abort("We reached the end of combat script without finding anything to do");
	return "";
}
