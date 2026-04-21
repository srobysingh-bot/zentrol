/**
 * Zentrol Card — Main Custom Lovelace Card
 *
 * Reads config, selects layout, renders remote UI, dispatches service calls.
 * Supports: firetv, tv, avr, simple layouts.
 *
 * Config example:
 *   type: custom:zentrol-card
 *   entity: remote.living_room
 *   layout: firetv
 *   custom_buttons:
 *     - name: Netflix
 *       icon: mdi:netflix
 *       command: netflix
 *   style:
 *     theme: dark
 *     button_radius: 50%
 */

import { BASE_STYLES, applyTheme } from './styles/theme.js';
import { ICONS, renderIcon } from './styles/icons.js';
import { ZentrolButton } from './components/button.js';
import { ZentrolGrid } from './components/grid.js';
import { FireTVLayout } from './layouts/firetv.js';
import { TVLayout } from './layouts/tv.js';
import { AVRLayout } from './layouts/avr.js';
import { SimpleLayout } from './layouts/simple.js';
import { ButtonOverrides } from './features/button_overrides.js';

// Make icons globally available for button component
window.__zentrolIcons = { renderIcon };

const LAYOUTS = {
  firetv: FireTVLayout,
  tv: TVLayout,
  avr: AVRLayout,
  simple: SimpleLayout,
};

class ZentrolCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._config = {};
    this._hass = null;
  }

  static get properties() {
    return {
      hass: {},
      config: {},
    };
  }

  set hass(hass) {
    const oldHass = this._hass;
    this._hass = hass;

    // Re-render on state change
    if (!oldHass || this._getEntityState(oldHass) !== this._getEntityState(hass)) {
      this._render();
    }
  }

  get hass() {
    return this._hass;
  }

  setConfig(config) {
    if (!config.entity) {
      throw new Error('Please define an entity');
    }
    this._config = {
      entity: config.entity,
      layout: config.layout || 'simple',
      custom_buttons: config.custom_buttons || [],
      apps: config.apps || null,
      button_overrides: config.button_overrides || {},
      style: {
        theme: 'dark',
        button_radius: '12px',
        ...(config.style || {}),
      },
    };
    this._render();
  }

  getCardSize() {
    return 8;
  }

  static getConfigElement() {
    return document.createElement('zentrol-card-editor');
  }

  static getStubConfig() {
    return {
      entity: '',
      layout: 'simple',
      custom_buttons: [],
      style: { theme: 'dark' },
    };
  }

  _getEntityState(hass) {
    if (!hass || !this._config.entity) return null;
    return hass.states[this._config.entity];
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;

    const state = this._getEntityState(this._hass);
    const isOn = state && state.state !== 'off' && state.state !== 'unavailable';
    const deviceName = state ? state.attributes.friendly_name || this._config.entity : this._config.entity;

    // Read device capabilities from entity state attributes (set by backend coordinator)
    const capabilities = (state && state.attributes && state.attributes.capabilities) || {
      power: true,
      volume: true,
      mute: true,
      navigation: true,
      media_controls: true,
      apps: false,
      text_input: false,
      source_select: false,
    };

    // Get layout
    const LayoutClass = LAYOUTS[this._config.layout] || LAYOUTS.simple;

    // Render layout content — pass capabilities so layouts can hide unsupported sections
    const layoutContent = LayoutClass.render({
      isOn,
      capabilities,
      customButtons: this._config.custom_buttons,
      apps: this._config.apps,
    });

    // Build complete HTML
    this.shadowRoot.innerHTML = `
      <style>
        ${BASE_STYLES}
        ${ZentrolButton.styles}
        ${ZentrolGrid.styles}
        ${LayoutClass.styles || ''}

        .zentrol-icon svg {
          width: 100%;
          height: 100%;
        }
      </style>
      <ha-card>
        <div class="zentrol-card" id="zentrol-root">
          <div class="zentrol-header">
            <span class="zentrol-title">${deviceName}</span>
            <span class="zentrol-status ${isOn ? 'on' : ''}"></span>
          </div>
          ${layoutContent}
        </div>
      </ha-card>
    `;

    // Apply theme
    const root = this.shadowRoot.getElementById('zentrol-root');
    if (root) {
      applyTheme(root, this._config.style.theme);

      // Apply custom button radius if set
      if (this._config.style.button_radius) {
        root.style.setProperty('--zentrol-btn-radius', this._config.style.button_radius);
      }
    }

    // Attach button listeners
    ZentrolButton.attachListeners(this.shadowRoot, (command) => {
      this._handleCommand(command);
    });
  }

  _handleCommand(command) {
    if (!this._hass || !this._config.entity) return;

    // Check for button overrides
    const override = ButtonOverrides.getOverride(command, this._config.button_overrides);
    if (override) {
      ButtonOverrides.executeOverride(this._hass, override);
      return;
    }

    // Send via zentrol service
    this._hass.callService('zentrol', 'send_command', {
      entity_id: this._config.entity,
      command: command,
    });
  }
}

// Register card
customElements.define('zentrol-card', ZentrolCard);

// Register with HA card picker
window.customCards = window.customCards || [];
window.customCards.push({
  type: 'zentrol-card',
  name: 'Zentrol Remote',
  description: 'Universal remote card with Firemote-style UI',
  preview: true,
});

console.info(
  '%c ZENTROL %c v1.0.0 ',
  'background: #6c63ff; color: white; font-weight: bold; padding: 2px 6px; border-radius: 4px 0 0 4px;',
  'background: #1a1a2e; color: #e0e0e0; padding: 2px 6px; border-radius: 0 4px 4px 0;'
);
