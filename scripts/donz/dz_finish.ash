// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// At low HP Autoscend marks its last attempt, then can stop even when
// the last two ordinary swings each took off well over the remaining HP.
boolean dz_ordinary_target(monster enemy) {
    return enemy.id > 0 && !enemy.boss && dz_hunter_level(enemy.id) == 0 &&
        enemy.physical_resistance < 80 && !auto_isShadowRiftMonster(enemy);
}
int dz_swing_hp(string state, int id, int round) {
    matcher mark = create_matcher("\\(dzSwing:" + id + ":" + round + ":(\\d+)\\)",state);
    return find(mark) ? group(mark,1).to_int() : 0;
}
boolean dz_close_finish(string state, string actions, int id, int round, int hp) {
    if (round < 2 || hp <= 0 || !contains_text(state,"(last attempt)") || contains_text(state,"(dzFinish)") ||
        !ends_with(actions,"attack;attack;")) return false;
    int before = dz_swing_hp(state,id,round-2);
    int last = dz_swing_hp(state,id,round-1);
    // HP deltas include passive damage. Discount both samples by 25%.
    return hp <= 0.75 * min(before-last,last-hp);
}
