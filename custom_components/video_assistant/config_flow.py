"""Config flow: URL del servidor VA + token de API (vat_...)."""
from __future__ import annotations

import hashlib
import logging

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_create_clientsession

from .client import VAClient, VAAuthError, VAError
from .const import CONF_PANEL_URL, CONF_SHOW_PANEL, CONF_TOKEN, CONF_URL, DOMAIN
from .panelurl import panel_target

_LOGGER = logging.getLogger(__name__)

DEFAULT_URL = "http://va.local:8098"


async def validate_connection(hass, url: str, token: str) -> None:
    """Levanta VAError/VAAuthError/VAUnavailable con mensajes legibles."""
    client = VAClient(async_create_clientsession(hass), url, token)
    await client.health()      # ¿es VA? ¿está vivo?
    await client.players()     # ¿el token vale?


class VAConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> "VAOptionsFlow":
        return VAOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, str] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            url = user_input[CONF_URL].strip().rstrip("/")
            token = user_input[CONF_TOKEN].strip()
            try:
                await validate_connection(self.hass, url, token)
            except VAAuthError:
                errors["base"] = "invalid_auth"
            except VAError as err:
                # «no es VA» merece su propio mensaje en el formulario
                errors["base"] = (
                    "not_va" if "no es un servidor" in str(err) else "cannot_connect"
                )
            else:
                await self.async_set_unique_id(
                    hashlib.sha256(url.encode()).hexdigest()
                )
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="Video Assistant",
                    data={CONF_URL: url, CONF_TOKEN: token},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_URL,
                        default=(user_input or {}).get(CONF_URL, DEFAULT_URL),
                    ): str,
                    vol.Required(
                        CONF_TOKEN,
                        default=(user_input or {}).get(CONF_TOKEN, ""),
                    ): str,
                }
            ),
            errors=errors or None,
        )


class VAOptionsFlow(OptionsFlow):
    """Sidebar panel: show it or not, and the address the browser should use."""

    async def async_step_init(self, user_input: dict | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                panel_target(self.config_entry.data[CONF_URL],
                             user_input.get(CONF_PANEL_URL, ""))
            except ValueError:
                errors[CONF_PANEL_URL] = "invalid_panel_url"
            else:
                return self.async_create_entry(data=user_input)
        cur = user_input or self.config_entry.options
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required(CONF_SHOW_PANEL, default=cur.get(CONF_SHOW_PANEL, True)): bool,
                vol.Optional(CONF_PANEL_URL, default=cur.get(CONF_PANEL_URL, "")): str,
            }),
            errors=errors or None,
        )
