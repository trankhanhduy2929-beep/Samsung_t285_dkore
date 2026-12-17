"""Provision the Dkore Lovelace dashboard on Home Assistant."""

from __future__ import annotations

import logging

from homeassistant.components import frontend
try:  # Home Assistant 2026.x exposes LOVELACE_DATA (a HassKey)
    from homeassistant.components.lovelace.const import LOVELACE_DATA
except ImportError:  # Home Assistant 2025.x used the plain "lovelace" domain key
    from homeassistant.components.lovelace.const import DOMAIN as LOVELACE_DATA
from homeassistant.components.lovelace.dashboard import DashboardsCollection, LovelaceStorage
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import DASHBOARD_ICON, DASHBOARD_TITLE, URL_PATH

_LOGGER = logging.getLogger(__name__)


async def async_ensure_dkore_dashboard(hass: HomeAssistant) -> None:
    """Create the separate 'Dkore' Lovelace dashboard when it is missing.

    The dashboard is a regular storage-mode Lovelace dashboard. Users can edit
    it in Home Assistant like any other dashboard, and Dkore reads the same live
    entity states through Home Assistant's own frontend and APIs.
    """
    lovelace_data = hass.data.get(LOVELACE_DATA)
    if lovelace_data is None:
        raise HomeAssistantError("Lovelace is not ready")

    dashboards = lovelace_data.dashboards
    if URL_PATH in dashboards:
        _async_ensure_panel(hass, URL_PATH, DASHBOARD_TITLE, DASHBOARD_ICON)
        return

    collection = DashboardsCollection(hass)
    await collection.async_load()
    item = next(
        (entry for entry in collection.async_items() if entry.get("url_path") == URL_PATH),
        None,
    )
    if item is None:
        item = await collection.async_create_item(
            {
                "url_path": URL_PATH,
                "title": DASHBOARD_TITLE,
                "icon": DASHBOARD_ICON,
                "show_in_sidebar": True,
                "require_admin": False,
            }
        )
        # StorageCollection normally saves after a 10 s delay. Persist right away
        # so the dashboard survives an immediate Home Assistant restart.
        try:
            await collection.store.async_save(collection._data_to_save())  # noqa: SLF001
        except Exception:  # pragma: no cover - defensive for HA version changes
            _LOGGER.debug("Immediate dashboard storage save failed; delayed save remains active", exc_info=True)

    dashboards[URL_PATH] = LovelaceStorage(hass, item)
    _async_ensure_panel(
        hass,
        URL_PATH,
        item.get("title", DASHBOARD_TITLE),
        item.get("icon", DASHBOARD_ICON),
    )


def _async_ensure_panel(
    hass: HomeAssistant, url_path: str, title: str, icon: str
) -> None:
    exists = getattr(frontend, "async_panel_exists", None)
    if exists is not None:
        if exists(hass, url_path):
            return
    else:  # Home Assistant 2025.x before async_panel_exists was added
        panels = hass.data.get(getattr(frontend, "DATA_PANELS", "frontend_panels"), {})
        if url_path in panels:
            return
    # show_in_sidebar defaults to True on every supported Home Assistant version;
    # leaving it implicit keeps this call compatible with 2025.x (which rejected it).
    frontend.async_register_built_in_panel(
        hass,
        "lovelace",
        frontend_url_path=url_path,
        require_admin=False,
        sidebar_title=title,
        sidebar_icon=icon,
        config={"mode": "storage"},
        update=False,
    )
