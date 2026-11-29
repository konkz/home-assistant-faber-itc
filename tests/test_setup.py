"""Config entry setup: an unreachable controller must not block the HA start."""
import asyncio
from types import MappingProxyType, SimpleNamespace

import pytest
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady, HomeAssistantError

import custom_components.faber_itc as integration
from custom_components.faber_itc import client as client_mod
from custom_components.faber_itc import coordinator as coordinator_mod
from custom_components.faber_itc.const import CONF_HOST, DOMAIN
from custom_components.faber_itc.switch import FaberPowerSwitch
from fake_controller import FakeController, closed_port


class FakeHttp:
    def __init__(self):
        self.registrations = 0

    async def async_register_static_paths(self, configs):
        self.registrations += 1


class FakeConfigEntries:
    def __init__(self):
        self.forwarded = []
        self._entries = {}

    async def async_forward_entry_setups(self, entry, platforms):
        self.forwarded.append(list(platforms))

    def async_get_known_entry(self, entry_id):
        return self._entries[entry_id]

    def async_update_entry(self, entry, **kwargs):
        # the real manager updates protected attrs internally; mirror that
        for key, value in kwargs.items():
            object.__setattr__(entry, key, value)


def _entry(options=None):
    return ConfigEntry(
        data={CONF_HOST: "127.0.0.1"},
        discovery_keys=MappingProxyType({}),
        domain=DOMAIN,
        minor_version=1,
        options=MappingProxyType(options or {}),
        source="user",
        state=ConfigEntryState.SETUP_IN_PROGRESS,
        subentries_data=None,
        title="ITC Controller (test)",
        unique_id=None,
        version=1,
    )


async def _hass(tmp_path):
    hass = HomeAssistant(str(tmp_path))
    hass.http = FakeHttp()
    hass.config_entries = FakeConfigEntries()
    return hass


async def _hanging_open_connection(*args, **kwargs):
    await asyncio.sleep(3600)


def test_setup_with_unresponsive_controller_is_retried(tmp_path, monkeypatch):
    """27.10.2026: setup hung until HA's stage-2 timeout cancelled it."""
    monkeypatch.setattr(client_mod, "TCP_TIMEOUT", 0.05)
    monkeypatch.setattr(client_mod.asyncio, "open_connection", _hanging_open_connection)

    async def scenario():
        hass = await _hass(tmp_path)
        with pytest.raises(ConfigEntryNotReady):
            await asyncio.wait_for(integration.async_setup_entry(hass, _entry()), 5)
        assert DOMAIN not in hass.data or not hass.data[DOMAIN]
        assert hass.config_entries.forwarded == []
        # retry (HA calls setup again) must not register the static path twice
        with pytest.raises(ConfigEntryNotReady):
            await asyncio.wait_for(integration.async_setup_entry(hass, _entry()), 5)
        assert hass.http.registrations == 1

    asyncio.run(scenario())


def test_setup_with_refused_connection_is_retried(tmp_path, monkeypatch):
    monkeypatch.setattr(integration, "DEFAULT_PORT", closed_port())

    async def scenario():
        hass = await _hass(tmp_path)
        with pytest.raises(ConfigEntryNotReady):
            await asyncio.wait_for(integration.async_setup_entry(hass, _entry()), 5)

    asyncio.run(scenario())


def test_slow_refresh_is_cut_off(tmp_path, monkeypatch):
    """Whatever hangs inside a refresh, the overall timeout ends it."""
    monkeypatch.setattr(coordinator_mod, "UPDATE_TIMEOUT", 0.2)

    async def hanging_fetch(self):
        await asyncio.sleep(3600)

    monkeypatch.setattr(client_mod.FaberITCClient, "fetch_data", hanging_fetch)

    async def scenario():
        hass = await _hass(tmp_path)
        with pytest.raises(ConfigEntryNotReady):
            await asyncio.wait_for(integration.async_setup_entry(hass, _entry()), 5)

    asyncio.run(scenario())


def test_setup_with_controller_loads(tmp_path, monkeypatch):
    async def scenario():
        fake = await FakeController(temp=22.4).start()
        monkeypatch.setattr(integration, "DEFAULT_PORT", fake.port)
        hass = await _hass(tmp_path)
        entry = _entry()
        try:
            assert await asyncio.wait_for(integration.async_setup_entry(hass, entry), 5)
            assert hass.config_entries.forwarded == [integration.PLATFORMS]
            coordinator = hass.data[DOMAIN][entry.entry_id]
            await asyncio.sleep(0.3)
            assert coordinator.data["temp"] == 22.4
        finally:
            await hass.data[DOMAIN][entry.entry_id].client.disconnect()
            await fake.stop()

    asyncio.run(scenario())


def test_migrate_v1_disables_legacy_switches(tmp_path):
    async def scenario():
        import types
        from homeassistant.helpers import entity_registry as er

        import custom_components.faber_itc as integration

        class StubRegistry:
            def __init__(self, mapping):
                self.mapping = mapping
                self.entries = {
                    entity_id: types.SimpleNamespace(disabled_by=None)
                    for entity_id in mapping.values()
                }
                self.updates = []

            def async_get_entity_id(self, domain, platform, unique_id):
                return self.mapping.get(unique_id)

            def async_get(self, entity_id):
                return self.entries[entity_id]

            def async_update_entity(self, entity_id, **kwargs):
                self.updates.append((entity_id, kwargs.get("disabled_by")))
                self.entries[entity_id].disabled_by = kwargs.get("disabled_by")

        entry = _entry()
        hass = await _hass(tmp_path)
        stub = StubRegistry({
            f"{entry.entry_id}_flame_level_2": "switch.flame_level_2",
            f"{entry.entry_id}_mode_wide": "switch.wide",
            f"{entry.entry_id}_power": "switch.power",
        })
        original_get = integration.er.async_get
        integration.er.async_get = lambda hass_arg: stub
        try:
            assert await integration.async_migrate_entry(hass, entry) is True
        finally:
            integration.er.async_get = original_get

        assert entry.version == 2
        disabled = {entity_id for entity_id, _ in stub.updates}
        assert disabled == {"switch.flame_level_2", "switch.wide"}
        assert all(
            disabled_by == er.RegistryEntryDisabler.INTEGRATION
            for _, disabled_by in stub.updates
        )

    asyncio.run(scenario())


def test_options_flow_stores_zero_is_off(tmp_path):
    async def scenario():
        from homeassistant.data_entry_flow import FlowResultType
        from custom_components.faber_itc.config_flow import FaberITCOptionsFlow

        entry = _entry()
        hass = await _hass(tmp_path)
        hass.config_entries._entries = {entry.entry_id: entry}

        flow = FaberITCOptionsFlow()
        flow.handler = entry.entry_id  # options flows use the entry id as handler
        flow.hass = hass

        form = await flow.async_step_init(None)
        assert form["type"] == FlowResultType.FORM

        result = await flow.async_step_init({"zero_is_off": False})
        assert result["type"] == FlowResultType.CREATE_ENTRY
        assert result["data"] == {"zero_is_off": False}

    asyncio.run(scenario())


def test_switch_rolls_back_when_command_fails(tmp_path):
    async def scenario():
        hass = await _hass(tmp_path)
        client = client_mod.FaberITCClient("127.0.0.1", closed_port())
        coordinator = coordinator_mod.FaberITCUpdateCoordinator(hass, client, _entry())
        coordinator.async_set_updated_data({"state": 0, "flame_height": 0, "flame_width": 0x64, "temp": 20.0})
        switch = FaberPowerSwitch(coordinator, _entry())
        assert not switch.is_on
        with pytest.raises(HomeAssistantError):
            await asyncio.wait_for(switch.async_turn_on(), 5)
        assert coordinator.data["state"] == 0
        assert not switch.is_on

    asyncio.run(scenario())

class FakeResources:
    """Lovelace storage-mode resource collection."""

    def __init__(self):
        self.items = []
        self.created = []

    def async_items(self):
        return list(self.items)

    async def async_create_item(self, data):
        self.created.append(data)
        self.items.append(dict(data, id="card"))


class FakeYamlResources:
    """Lovelace YAML-mode resources: a read-only list."""

    def async_items(self):
        return [{"url": "/local/foo.js"}]


def test_card_resource_is_registered_once():
    async def scenario():
        res = FakeResources()
        hass = SimpleNamespace(data={"lovelace": SimpleNamespace(resources=res)})
        await integration.async_register_card_resource(hass)
        assert res.created == [
            {"res_type": "module", "url": "/faber_itc_card/faber-itc-card.js"}
        ]
        # a second (retried) setup must not create it again
        await integration.async_register_card_resource(hass)
        assert len(res.created) == 1

    asyncio.run(scenario())


def test_card_resource_with_versioned_url_is_recognized():
    """A manually registered resource with a query string must not be duplicated."""

    async def scenario():
        res = FakeResources()
        res.items = [{"url": "/faber_itc_card/faber-itc-card.js?v=1"}]
        hass = SimpleNamespace(data={"lovelace": SimpleNamespace(resources=res)})
        await integration.async_register_card_resource(hass)
        assert res.created == []

    asyncio.run(scenario())


def test_card_resource_yaml_mode_is_a_no_op():
    """In YAML mode there is no async_create_item: log a hint, don't crash."""

    async def scenario():
        hass = SimpleNamespace(
            data={"lovelace": SimpleNamespace(resources=FakeYamlResources())}
        )
        await integration.async_register_card_resource(hass)

    asyncio.run(scenario())


def test_card_resource_without_lovelace_is_a_no_op():
    async def scenario():
        await integration.async_register_card_resource(SimpleNamespace(data={}))

    asyncio.run(scenario())
