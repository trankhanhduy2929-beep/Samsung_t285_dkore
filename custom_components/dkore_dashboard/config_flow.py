"""Config flow for Dkore Dashboard."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries

from .const import DASHBOARD_TITLE, DOMAIN


class DkoreDashboardConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Create the single Dkore Dashboard integration entry."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Confirm adding the dashboard."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            return self.async_create_entry(title=DASHBOARD_TITLE, data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))
