// Don Zombie 1.4 | generated companion for loathers/autoscend
// Adapted from Autoscend by its contributors, based on sl_ascend and cc_ascend.
// https://github.com/loathers/autoscend | CC BY-NC-SA 4.0
// https://creativecommons.org/licenses/by-nc-sa/4.0/
// Changes: Softcore Zombie Slayer setup, gear and combat protection, supply
// verification, pull priorities, skill route, horde checks, BCZ Blood Bath, Diner routing, Codpiece setup and prism controls.
// Use the wearable item by ID so the script still parses with older item data.
item dz_petasus() {
    item hat = to_item(12531);
    return hat.to_slot() == $slot[hat] ? hat : $item[none];
}
boolean dz_petasus_on() {
    return get_property("donZ_petasusMode") != "off";
}
boolean dz_petasus_ready(item hat) {
    return hat != $item[none] && (equipped_item($slot[hat]) == hat || item_amount(hat) > 0) &&
        auto_can_equip(hat);
}
// The Maximizer can prune a lower-scoring hat before testing a minimum.
// Leave those searches, resistance checks and required gear alone.
string dz_petasus_goal(string req) {
    string lower = to_lower_case(req);
    if (contains_text(lower,"petasus") || contains_text(lower,"12531")) return req;
    if (find(create_matcher("(?:^|[^a-z])min(?:imum)?\\b",lower)) ||
        dz_has_goal(req,"(?:hot|cold|spooky|stench|sleaze) res(?:istance)?")) return req;
    foreach i,part in split_string(lower,",") {
        string term = dz_trim(part);
        if (term == "-hat" || starts_with(term,"+outfit ") || starts_with(term,"outfit ")) return req;
        matcher required = create_matcher("^\\+?equip\\s+(.+)$",term);
        if (find(required) && to_item(group(required,1)).to_slot() == $slot[hat]) return req;
    }
    return req + (req == "" || ends_with(req,",") ? "" : ",") + "+750bonus pegasus petasus";
}
string dz_prefer_petasus(string req) {
    if (!dz_petasus_on() || !dz_current() || !dz_softcore_zombie() ||
        get_property("auto_equipment_override_hat") != "" || get_property("_auto_maximize_equip_hat") != "" ||
        !dz_petasus_ready(dz_petasus())) return req;
    return dz_petasus_goal(req);
}
void dz_petasus_config(string mode) {
    if (mode == "on" || mode == "off") set_property("donZ_petasusMode",mode);
    item hat = dz_petasus();
    string state = "not on hand";
    if (hat == $item[none]) state = "update KoLmafia for hat support";
    else if (equipped_item($slot[hat]) == hat) state = "worn";
    else if (item_amount(hat) > 0) state = dz_petasus_ready(hat) ? "in inventory" : "cannot equip yet";
    else if (storage_amount(hat) > 0) state = "in storage";
    else if (item_amount(to_item(12530)) > 0) state = "still packaged";
    string overrideHat = get_property("auto_equipment_override_hat");
    auto_log_info("Pegasus petasus | preference " + (dz_petasus_on() ? "on" : "off") + " | " + state +
        (overrideHat == "" ? "" : " | hat override " + overrideHat));
}
