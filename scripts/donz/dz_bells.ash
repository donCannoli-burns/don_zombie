// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// The fallback uses only the unboxed workshed item. Keep older Mafia builds loadable.
item dz_choir() { return to_item(12397); }
string dz_bells_mode() {
    string mode = get_property("donZ_bellsMode");
    return mode == "" || mode == "auto" ? "auto" : "off";
}
string dz_bells_plan(string mode, string shed, boolean enabled, item installed, boolean used, boolean train, boolean choir) {
    if (!enabled) return "disabled";
    if (mode != "auto" && mode != "brains") return "train mode " + mode;
    if (shed != "" && to_lower_case(dz_trim(shed)) != "auto") return "auto_workshed = " + shed;
    if (installed != $item[none]) return to_int(installed) == 12397 ? "tune" : "keeping " + installed;
    if (used) return "workshed change already used";
    if (train) return "train takes priority";
    return choir ? "install" : "no usable Choir in inventory";
}
string dz_bells_action() {
    item choir = dz_choir();
    if (choir == $item[none]) return "update KoLmafia for Choir support";
    if (!have_workshed()) return "workshed unavailable";
    return dz_bells_plan(dz_train_mode(),get_property("auto_workshed"),dz_bells_mode() == "auto",
        get_workshed(),get_property("_workshedItemUsed").to_boolean(),canSetWorkshed($item[model train set]),canSetWorkshed(choir));
}
boolean dz_bells_muscle(string bits) {
    return find(create_matcher("^0001[01]{3}$",bits));
}
void dz_bells_status() {
    string info = "Hell's Bell Choir | " + dz_bells_mode();
    if (my_id().to_int() > 0) {
        string plan = dz_bells_action();
        boolean installed = get_workshed() != $item[none] && get_workshed() == dz_choir();
        if (installed) info += dz_bells_muscle(get_property("hellsBellChoirBells")) ? " | Muscle active" : " | installed";
        else if (dz_choir() != $item[none] && item_amount(dz_choir()) > 0) info += " | in inventory";
        if (plan == "install") plan = "install and select Muscle on run";
        if (plan == "tune") plan = "keep Muscle selected on run";
        info += " | " + plan;
    }
    auto_log_info(info);
}
// Choice 1643 stores the passive in the upper four bits and the demon in the low three.
int dz_bells_value(string page) {
    matcher value = create_matcher('<div id="hb" data-value="([0-9]{1,3})"',page);
    if (!find(value)) return -1;
    int n = to_int(group(value,1));
    return n < 128 ? n : -1;
}
int dz_bells_target(int current) {
    return current < 0 || current > 127 ? -1 : 8 + current % 8;
}
void dz_idle();
int dz_bells_read() {
    string page = visit_url("campground.php?action=workshed");
    if (!handling_choice() || last_choice() != 1643 || get_workshed() != dz_choir())
        abort("[Don Zombie] Expected Hell's Bell Choir controls. Check the workshed in relay.");
    return dz_bells_value(page);
}
void dz_bells_setup() {
    if (!dz_softcore_zombie()) return;
    string plan = dz_bells_action();
    if (plan != "install" && plan != "tune") return;
    if (plan == "tune" && dz_bells_muscle(get_property("hellsBellChoirBells"))) return;
    dz_guard();
    dz_idle();
    if (plan == "install") {
        auto_log_warning("No train available. Installing Hell's Bell Choir for Muscle.", "blue");
        if (!use(1,dz_choir()) || get_workshed() != dz_choir())
            abort("[Don Zombie] Could not confirm Choir installation. Check your workshed before resuming.");
        dz_idle();
    }
    // Read the current demon from the game before changing the passive, even on a fresh install.
    int current = dz_bells_read();
    int target = dz_bells_target(current);
    if (target >= 0 && current != target) {
        run_choice(1,"bells=" + target);
        if (handling_choice() && last_choice() == 1643) visit_url("main.php");
        dz_idle();
        // Mafia can record the submitted value even on rejection. Verify the server's value.
        current = dz_bells_read();
    }
    visit_url("main.php");
    dz_idle();
    if (target < 0 || current != target || !dz_bells_muscle(get_property("hellsBellChoirBells")))
        abort("[Don Zombie] Could not confirm Muscle on Hell's Bell Choir. Check it in relay or use don_zombie bells off.");
    auto_log_info("Hell's Bell Choir confirmed | Muscle substats | demon selection preserved", "green");
}
