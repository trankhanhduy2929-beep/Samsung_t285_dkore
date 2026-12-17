"""Offline checks for the Dkore Dashboard provisioning logic.

These tests stub the small Home Assistant surface used by dashboard.py so they
run without installing Home Assistant. They cover both the 2026.x frontend API
and the 2025.x API (no async_panel_exists, no show_in_sidebar keyword).
"""

from __future__ import annotations

import asyncio
import importlib.util
from pathlib import Path
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[1] / "custom_components" / "dkore_dashboard"

STATE = {"store_items": {}, "saved": 0, "panels": {}, "registered": []}


class HomeAssistantError(Exception):
    pass


class HomeAssistant:
    pass


class FakeStore:
    async def async_save(self, data):
        STATE["saved"] += 1
        STATE["store_items"] = {
            item["id"]: dict(item) for item in data.get("items", [])
        }


class DashboardsCollection:
    def __init__(self, hass):
        self.hass = hass
        self.store = FakeStore()
        self.data = {}

    async def async_load(self):
        self.data = {key: dict(value) for key, value in STATE["store_items"].items()}

    def async_items(self):
        return list(self.data.values())

    async def async_create_item(self, data):
        url_path = data["url_path"]
        if url_path in STATE["panels"]:
            raise HomeAssistantError("panel already exists")
        item = {"id": url_path, **data}
        self.data[item["id"]] = item
        return item

    def _data_to_save(self):
        return {"items": list(self.data.values())}


class LovelaceStorage:
    def __init__(self, hass, item):
        self.hass = hass
        self.config = item


frontend = types.ModuleType("homeassistant.components.frontend")
frontend.DATA_PANELS = "frontend_panels"


def _register_panel(hass, component_name, **kwargs):
    if STATE.get("legacy") and "show_in_sidebar" in kwargs:
        raise TypeError("2025.x frontend does not accept show_in_sidebar")
    path = kwargs["frontend_url_path"]
    hass.data.setdefault("frontend_panels", {})[path] = {
        "component": component_name,
        **kwargs,
    }
    STATE["panels"][path] = {"component": component_name, **kwargs}
    STATE["registered"].append({"component": component_name, **kwargs})


def _panel_exists(hass, path):
    return path in hass.data.get("frontend_panels", {})


frontend.async_register_built_in_panel = _register_panel
frontend.async_panel_exists = _panel_exists

homeassistant = types.ModuleType("homeassistant")
core = types.ModuleType("homeassistant.core")
core.HomeAssistant = HomeAssistant
exceptions = types.ModuleType("homeassistant.exceptions")
exceptions.HomeAssistantError = HomeAssistantError
components = types.ModuleType("homeassistant.components")
components.frontend = frontend
lovelace = types.ModuleType("homeassistant.components.lovelace")
lovelace_const = types.ModuleType("homeassistant.components.lovelace.const")
lovelace_const.DOMAIN = "lovelace"
lovelace_const.LOVELACE_DATA = "lovelace"
lovelace_dashboard = types.ModuleType("homeassistant.components.lovelace.dashboard")
lovelace_dashboard.DashboardsCollection = DashboardsCollection
lovelace_dashboard.LovelaceStorage = LovelaceStorage
lovelace.const = lovelace_const
lovelace.dashboard = lovelace_dashboard
components.lovelace = lovelace

for name, module in {
    "homeassistant": homeassistant,
    "homeassistant.core": core,
    "homeassistant.exceptions": exceptions,
    "homeassistant.components": components,
    "homeassistant.components.frontend": frontend,
    "homeassistant.components.lovelace": lovelace,
    "homeassistant.components.lovelace.const": lovelace_const,
    "homeassistant.components.lovelace.dashboard": lovelace_dashboard,
}.items():
    sys.modules[name] = module

package = types.ModuleType("dkore_dashboard")
package.__path__ = [str(ROOT)]
sys.modules["dkore_dashboard"] = package


def _load(module_name: str, filename: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


const = _load("dkore_dashboard.const", "const.py")
dashboard = _load("dkore_dashboard.dashboard", "dashboard.py")


class FakeHass:
    def __init__(self):
        self.data = {
            "lovelace": types.SimpleNamespace(dashboards={}),
            "frontend_panels": {},
        }


class DashboardProvisioningTest(unittest.TestCase):
    def setUp(self):
        STATE.update(
            {"store_items": {}, "saved": 0, "panels": {}, "registered": [], "legacy": False}
        )
        frontend.async_panel_exists = _panel_exists

    def test_creates_storage_dashboard_panel_and_is_idempotent(self):
        hass = FakeHass()
        asyncio.run(dashboard.async_ensure_dkore_dashboard(hass))

        self.assertIn(const.URL_PATH, hass.data["lovelace"].dashboards)
        stored = STATE["store_items"][const.URL_PATH]
        self.assertEqual(stored["url_path"], "dkore-dashboard")
        self.assertEqual(stored["title"], "Dkore")
        self.assertEqual(stored["icon"], "mdi:tablet-dashboard")
        self.assertTrue(stored["show_in_sidebar"])
        self.assertFalse(stored["require_admin"])
        self.assertEqual(STATE["saved"], 1)

        panel = hass.data["frontend_panels"][const.URL_PATH]
        self.assertEqual(panel["component"], "lovelace")
        self.assertEqual(panel["config"], {"mode": "storage"})
        self.assertEqual(panel["sidebar_title"], "Dkore")
        self.assertEqual(panel["sidebar_icon"], "mdi:tablet-dashboard")
        self.assertFalse(panel["require_admin"])
        self.assertNotIn("show_in_sidebar", panel)

        asyncio.run(dashboard.async_ensure_dkore_dashboard(hass))
        self.assertEqual(len(STATE["store_items"]), 1)
        self.assertEqual(STATE["saved"], 1)
        self.assertEqual(len(STATE["registered"]), 1)

    def test_loads_existing_stored_dashboard_without_duplicating(self):
        STATE["store_items"][const.URL_PATH] = {
            "id": const.URL_PATH,
            "url_path": const.URL_PATH,
            "title": "Dkore",
            "icon": "mdi:tablet-dashboard",
            "show_in_sidebar": True,
            "require_admin": False,
        }
        hass = FakeHass()
        asyncio.run(dashboard.async_ensure_dkore_dashboard(hass))
        self.assertIn(const.URL_PATH, hass.data["lovelace"].dashboards)
        self.assertIn(const.URL_PATH, hass.data["frontend_panels"])
        self.assertEqual(STATE["saved"], 0)
        self.assertEqual(len(STATE["registered"]), 1)

    def test_keeps_existing_dashboard_and_repairs_missing_panel(self):
        hass = FakeHass()
        existing = object()
        hass.data["lovelace"].dashboards[const.URL_PATH] = existing
        asyncio.run(dashboard.async_ensure_dkore_dashboard(hass))
        self.assertIs(hass.data["lovelace"].dashboards[const.URL_PATH], existing)
        self.assertIn(const.URL_PATH, hass.data["frontend_panels"])
        self.assertEqual(STATE["saved"], 0)

    def test_compatible_with_2025_frontend_api_without_panel_exists(self):
        STATE["legacy"] = True
        del frontend.async_panel_exists
        hass = FakeHass()
        asyncio.run(dashboard.async_ensure_dkore_dashboard(hass))
        self.assertIn(const.URL_PATH, hass.data["frontend_panels"])
        self.assertEqual(STATE["registered"][0]["component"], "lovelace")

        asyncio.run(dashboard.async_ensure_dkore_dashboard(hass))
        self.assertEqual(len(STATE["registered"]), 1)


if __name__ == "__main__":
    unittest.main()
