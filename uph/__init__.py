# Unified Party Hub (UPH) - package initializer
# Exposes global utilities used across all modules

__version__ = "2.2.0"

# Import core API functions so they become available as:
#    uph.get_party_type_list()
#    uph.make_key()
#    uph.get_cached_key()
#    etc.

from .utils.cache_api import (
    make_key,
    get_cached_key,
    get_pm_parties_key,
    get_party_to_pm_key,
    get_party_type_list,
    get_cached_party_to_pm_map,
)

# Optional but useful:
# expose important helpers used in many modules
from .controllers.queries import get_linked_parties_list
