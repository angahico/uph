import frappe
from uph.controllers.queries import get_linked_parties_list

__all__ = [
    "get_cached_key",
    "get_cached",
    "update_cached",
    "delete_cached",
    "get_party_type_list",
    "get_cached_party_master_parties",
    "update_cached_party_master_parties",
    "update_cached_party_to_pm_data",
    "get_pm_parties_key",
    "get_party_to_pm_key",
    "get_cached_party_to_pm_map",
    "make_key",
]

UPH_cached_key_map = {
    "parties": "UPH_hash:PartyMaster|List_Parties",
    "get_parties": "UPH_hash:PartyMaster|List_Parties",
    "get_party_master_parties": "UPH_hash:PartyMaster|List_Parties",
    "Party Master Role": "UPH_hash:PartyMaster|Roles List",
    "get_party_master_roles": "UPH_hash:PartyMaster|Roles List",
    "get_pm_roles": "UPH_hash:PartyMaster|Roles List",
    "party_master.roles": "UPH_hash:PartyMaster|Roles List",
    "roles": "UPH_hash:PartyMaster|Roles List",
    "get_unset_party_master_parties_list": "UPH_hash: All Unset Parties",
    "unseted_parties": "UPH_hash: All Unset Parties",
    "get_party_to_pm_list": "UPH_hash:PartiesToPartyMaster",
    "get_parties_to_pm_list": "UPH_hash:PartiesToPartyMaster",
    "get_all_parties_to_pm_map": "UPH_hash:PartiesToPartyMaster",
    "functional_document_as_dict": "UPH:functional_doctypes",
    "document_type": "UPH:functional_doctypes",
}

def make_key(name: str):
    return f"UPH:{name}"

def get_cached_key(key: str):
    if not UPH_cached_key_map.get(key):
        raise ValueError(f"Invalid key: {key}")
    return UPH_cached_key_map[key]

def get_cached(*args):
    key = args[0]
    if len(args) > 1:
        return frappe.cache.hget(UPH_cached_key_map[key], args[1])
    return frappe.cache.hget(UPH_cached_key_map[key])

def update_cached(hash, field, value):
    if not value:
        return
    key = UPH_cached_key_map[hash]
    frappe.cache.hset(key, field, value)

def delete_cached(key):
    frappe.cache.hdel(UPH_cached_key_map[key])

def get_party_type_list():
    key = "uph_PartyTypeListName"

    def generator():
        party_type = frappe.cache.get_value(key)
        if party_type:
            return party_type
        party_type = frappe.db.get_all("Party Type", pluck="name", order_by="name asc")
        frappe.cache.set_value(key, party_type)
        return party_type

    base_list = frappe.local_cache(key, "list", generator, regenerate_if_none=True)

    additional_party_types = [
        "Patient",
        "Beneficiary",
        "CRM Lead",
        "Lead",
        "Prospect",
        "Instructor",
        "Guardian",
        "Healthcare Practitioner",
        "Guide",
        "Job Applicant",
    ]

    return sorted(set(base_list + additional_party_types))

def get_pm_parties_key():
    return "PartyMaster|List_Parties"

def get_cached_party_master_parties(party_master, party_type=None):
    key = get_pm_parties_key()
    parties = frappe.cache.hget(key, party_master)

    if parties:
        if party_type:
            return [p for p in parties if p.get("party_type") == party_type] or []
        return parties

    parties = get_linked_parties_list(party_master)
    if parties:
        frappe.cache.hset(key, party_master, parties)
        if party_type:
            return [p for p in parties if p.get("party_type") == party_type] or []
        return parties

def get_party_to_pm_key(party_type):
    return f"PartyToPartyMaster | {party_type}"

def get_cached_party_to_pm_map(party_type, party):
    key = get_party_to_pm_key(party_type)
    party_master = frappe.cache.hget(key, party)
    if party_master:
        return None if party_master == "None" else party_master

    party_master = frappe.db.get_value(party_type, party, "party_master")
    if party_master:
        frappe.cache.hset(key, party, party_master)
    return party_master

def update_cached_party_master_parties(party_master):
    if isinstance(party_master, str):
        party_master = [party_master]

    key = get_pm_parties_key()
    for p in party_master:
        parties = get_linked_parties_list(p)
        if parties:
            frappe.cache.hset(key, p, parties)

def update_cached_party_to_pm_data(party_type, party, new_party_master=None, old_party_master=None):
    if old_party_master == new_party_master:
        return

    pm_parties_key = get_pm_parties_key()
    party_to_pm = get_party_to_pm_key(party_type)

    if old_party_master and (parties := frappe.cache.hget(pm_parties_key, old_party_master)):
        parties = [p for p in parties if not (p.get("name") == party and p.get("party_type") == party_type)]
        frappe.cache.hset(pm_parties_key, old_party_master, parties)

    party_master = new_party_master if new_party_master else "None"
    frappe.cache.hset(party_to_pm, party, party_master)

    if new_party_master:
        parties = get_linked_parties_list(new_party_master)
        frappe.cache.hset(pm_parties_key, new_party_master, parties)
