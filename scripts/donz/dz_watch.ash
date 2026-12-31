// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Local fight observer, installed only for the duration of this run.
import <donz/dz_core.ash>
import <donz/dz_diner.ash>
void main(string event, string meta, string page) {
    if (event != "COMBAT_ROUND" || !dz_current() || my_path() != $path[Zombie Slayer]) return;
    int id = last_monster().id;
    if (contains_text(meta, "Deputy Nick Soames")) id = 1220;
    dz_diner_observe(id,page);
    int lvl = dz_hunter_level(id);
    if (lvl == 0) return;
    boolean won = contains_text(page,"<!--WINWINWIN-->");
    if (won && lvl > get_property("donZ_hunter").to_int()) {
        set_property("donZ_hunter",lvl);
        set_property("donZ_hunterTurn",my_turncount());
        print("[Don Zombie] Hunter " + lvl + " defeated at turn " + my_turncount() + ".", "blue");
    }
    if (dz_done(dz_state())) return;
    if (id == 1220) {
        if (get_property("donZ_clan").to_int() != get_clan_id()) {
            dz_record("unverified");
            return;
        }
        dz_record(dz_next(dz_state(),page));
    } else if (lvl > 8) dz_record("unverified");
}
