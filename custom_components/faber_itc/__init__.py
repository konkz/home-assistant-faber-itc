import logging
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.const import LOVELACE_DATA
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, CONF_HOST, DEFAULT_PORT
from .client import FaberITCClient
from .coordinator import FaberITCUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

STATIC_PATH_REGISTERED = f"{DOMAIN}_static_path_registered"
CARD_RESOURCE_URL = "/faber_itc_card/faber-itc-card.js"
PLATFORMS = ["sensor", "switch", "number", "select", "climate"]

LEGACY_SWITCH_KEYS = (
    *[f"flame_level_{level}" for level in range(5)],
    "mode_narrow",
    "mode_wide",
)


def _disable_legacy_switches(registry, entry) -> int:
    """Disable legacy level/pilot/burner switches in the entity registry.

    They stay available for existing automations but are disabled by
    default (the flame height/width entities cover them).
    """
    disabled = 0
    for key in LEGACY_SWITCH_KEYS:
        entity_id = registry.async_get_entity_id(
            "switch", DOMAIN, f"{entry.entry_id}_{key}"
        )
        if not entity_id:
            continue
        registry_entry = registry.async_get(entity_id)
        if registry_entry is not None and registry_entry.disabled_by is None:
            registry.async_update_entity(
                entity_id, disabled_by=er.RegistryEntryDisabler.INTEGRATION
            )
            disabled += 1
    return disabled


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate a config entry to the latest version."""
    if entry.version > 2:
        # Downgrading from a future version is not supported
        return False

    if entry.version < 2:
        registry = er.async_get(hass)
        disabled = _disable_legacy_switches(registry, entry)
        hass.config_entries.async_update_entry(entry, version=2)
        _LOGGER.debug(
            "Migrated %s to version 2 (%d legacy switches disabled)",
            entry.entry_id,
            disabled,
        )

    return True


async def async_register_card_resource(hass: HomeAssistant):
    """Register the dashboard card as a Lovelace resource (idempotent).

    Only possible in Lovelace storage mode (the default); in YAML mode the
    resources live in configuration.yaml and cannot be written.
    """
    try:
        resources = getattr(hass.data.get(LOVELACE_DATA), "resources", None)
        if resources is None or not hasattr(resources, "async_create_item"):
            _LOGGER.info(
                "Lovelace runs in YAML mode - please add the card resource manually: %s",
                CARD_RESOURCE_URL,
            )
            return
        # compare without query string: a manually registered resource with a
        # versioned URL (e.g. ".../faber-itc-card.js?v=1") must be recognized
        if CARD_RESOURCE_URL in {
            item.get("url", "").split("?", 1)[0] for item in resources.async_items()
        }:
            return
            return
        await resources.async_create_item(
            {"res_type": "module", "url": CARD_RESOURCE_URL}
        )
        _LOGGER.debug("Registered dashboard card resource: %s", CARD_RESOURCE_URL)
    except Exception as err:
        _LOGGER.warning(
            "Could not register the dashboard card resource automatically: %s", err
        )

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Set up Faber ITC from a config entry."""
    _LOGGER.debug("Setting up integration for host: %s", entry.data.get(CONF_HOST))
    
    # Register 'branding' folder for entity icons and the dashboard card
    # (once, setup may be retried)
    if not hass.data.get(STATIC_PATH_REGISTERED):
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    "/faber_itc_static",
                    hass.config.path("custom_components/faber_itc/branding"),
                    True,
                ),
                StaticPathConfig(
                    "/faber_itc_card",
                    hass.config.path("custom_components/faber_itc/frontend"),
                    False,
                ),
            ]
        )
        hass.data[STATIC_PATH_REGISTERED] = True

    # Register the dashboard card so no manual "Add resource" step is needed
    await async_register_card_resource(hass)

    host = entry.data[CONF_HOST]
    client = FaberITCClient(host, DEFAULT_PORT)
    coordinator = FaberITCUpdateCoordinator(hass, client, entry)
    
    # Bounded by UPDATE_TIMEOUT; raises ConfigEntryNotReady (HA retries later)
    # instead of blocking the HA start when the controller does not answer.
    try:
        await coordinator.async_config_entry_first_refresh()
    except BaseException:
        await client.disconnect()
        raise
    
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator
    
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        coordinator = hass.data[DOMAIN].pop(entry.entry_id)
        await coordinator.client.disconnect()
    return unload_ok
