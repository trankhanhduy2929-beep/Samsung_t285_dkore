"""Dkore Dashboard – a dedicated Lovelace dashboard mirrored to Dkore tablets."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .dashboard import async_ensure_dkore_dashboard


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Dkore Dashboard and ensure its Lovelace dashboard exists."""
    await async_ensure_dkore_dashboard(hass)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = entry
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the integration.

    The Lovelace dashboard and its user configuration are intentionally kept,
    so uninstalling/reinstalling the integration does not delete the layout.
    """
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    return True
