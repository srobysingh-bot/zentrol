/**
 * Zentrol Card Editor — Visual configuration editor
 * Entity picker, layout selector, custom button list
 */

const LAYOUT_OPTIONS = [
  { value: 'firetv', label: 'Fire TV' },
  { value: 'tv', label: 'Standard TV' },
  { value: 'avr', label: 'AVR / Receiver' },
  { value: 'simple', label: 'Simple' },
];

const THEME_OPTIONS = [
  { value: 'dark', label: 'Dark' },
  { value: 'light', label: 'Light' },
];

class ZentrolCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._config = {};
    this._hass = null;
  }

  set hass(hass) {
    this._hass = hass;
  }

  setConfig(config) {
    this._config = {
      entity: config.entity || '',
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

  _render() {
    if (!this.shadowRoot) return;

    const layoutOptions = LAYOUT_OPTIONS.map(
      (opt) =>
        `<option value="${opt.value}" ${this._config.layout === opt.value ? 'selected' : ''}>${opt.label}</option>`
    ).join('');

    const themeOptions = THEME_OPTIONS.map(
      (opt) =>
        `<option value="${opt.value}" ${
          this._config.style.theme === opt.value ? 'selected' : ''
        }>${opt.label}</option>`
    ).join('');

    const customButtonsHtml = (this._config.custom_buttons || [])
      .map(
        (btn, i) => `
        <div class="custom-btn-row" data-index="${i}">
          <input type="text" class="editor-input" placeholder="Name" value="${btn.name || ''}" data-field="name" data-index="${i}" />
          <input type="text" class="editor-input" placeholder="mdi:icon" value="${btn.icon || ''}" data-field="icon" data-index="${i}" />
          <input type="text" class="editor-input" placeholder="command" value="${btn.command || ''}" data-field="command" data-index="${i}" />
          <button class="remove-btn" data-index="${i}">✕</button>
        </div>
      `
      )
      .join('');

    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          font-family: 'Segoe UI', system-ui, sans-serif;
        }

        .editor {
          padding: 16px;
        }

        .editor-group {
          margin-bottom: 16px;
        }

        .editor-label {
          display: block;
          font-size: 12px;
          font-weight: 600;
          text-transform: uppercase;
          letter-spacing: 0.5px;
          color: var(--secondary-text-color, #888);
          margin-bottom: 6px;
        }

        .editor-input, .editor-select {
          width: 100%;
          padding: 8px 12px;
          border: 1px solid var(--divider-color, #e0e0e0);
          border-radius: 8px;
          background: var(--card-background-color, #fff);
          color: var(--primary-text-color, #333);
          font-size: 14px;
          box-sizing: border-box;
          outline: none;
          transition: border-color 0.2s;
        }

        .editor-input:focus, .editor-select:focus {
          border-color: #6c63ff;
        }

        .custom-btn-row {
          display: flex;
          gap: 6px;
          margin-bottom: 6px;
          align-items: center;
        }

        .custom-btn-row .editor-input {
          flex: 1;
          padding: 6px 8px;
          font-size: 12px;
        }

        .add-btn {
          display: inline-flex;
          align-items: center;
          gap: 4px;
          padding: 6px 14px;
          background: #6c63ff;
          color: white;
          border: none;
          border-radius: 8px;
          cursor: pointer;
          font-size: 12px;
          font-weight: 600;
          transition: filter 0.2s;
        }

        .add-btn:hover {
          filter: brightness(1.15);
        }

        .remove-btn {
          padding: 4px 8px;
          background: rgba(239, 68, 68, 0.15);
          color: #ef4444;
          border: 1px solid rgba(239, 68, 68, 0.3);
          border-radius: 6px;
          cursor: pointer;
          font-size: 12px;
          transition: background 0.2s;
        }

        .remove-btn:hover {
          background: rgba(239, 68, 68, 0.3);
        }
      </style>
      <div class="editor">
        <div class="editor-group">
          <label class="editor-label">Entity</label>
          <input
            class="editor-input"
            id="entity"
            type="text"
            placeholder="remote.living_room"
            value="${this._config.entity}"
          />
        </div>

        <div class="editor-group">
          <label class="editor-label">Layout</label>
          <select class="editor-select" id="layout">
            ${layoutOptions}
          </select>
        </div>

        <div class="editor-group">
          <label class="editor-label">Theme</label>
          <select class="editor-select" id="theme">
            ${themeOptions}
          </select>
        </div>

        <div class="editor-group">
          <label class="editor-label">Button Radius</label>
          <input
            class="editor-input"
            id="button_radius"
            type="text"
            placeholder="12px"
            value="${this._config.style.button_radius || '12px'}"
          />
        </div>

        <div class="editor-group">
          <label class="editor-label">Custom Buttons</label>
          <div id="custom-buttons-list">
            ${customButtonsHtml}
          </div>
          <button class="add-btn" id="add-custom-btn">+ Add Button</button>
        </div>
      </div>
    `;

    // Attach listeners
    this.shadowRoot.getElementById('entity').addEventListener('change', (e) => {
      this._updateConfig({ entity: e.target.value });
    });

    this.shadowRoot.getElementById('layout').addEventListener('change', (e) => {
      this._updateConfig({ layout: e.target.value });
    });

    this.shadowRoot.getElementById('theme').addEventListener('change', (e) => {
      this._updateConfig({
        style: { ...this._config.style, theme: e.target.value },
      });
    });

    this.shadowRoot.getElementById('button_radius').addEventListener('change', (e) => {
      this._updateConfig({
        style: { ...this._config.style, button_radius: e.target.value },
      });
    });

    this.shadowRoot.getElementById('add-custom-btn').addEventListener('click', () => {
      const buttons = [...(this._config.custom_buttons || [])];
      buttons.push({ name: '', icon: '', command: '' });
      this._updateConfig({ custom_buttons: buttons });
    });

    // Custom button field changes
    this.shadowRoot.querySelectorAll('.custom-btn-row .editor-input').forEach((input) => {
      input.addEventListener('change', (e) => {
        const idx = parseInt(e.target.dataset.index, 10);
        const field = e.target.dataset.field;
        const buttons = [...(this._config.custom_buttons || [])];
        buttons[idx] = { ...buttons[idx], [field]: e.target.value };
        this._updateConfig({ custom_buttons: buttons });
      });
    });

    // Remove buttons
    this.shadowRoot.querySelectorAll('.remove-btn').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        const idx = parseInt(e.target.dataset.index, 10);
        const buttons = [...(this._config.custom_buttons || [])];
        buttons.splice(idx, 1);
        this._updateConfig({ custom_buttons: buttons });
      });
    });
  }

  _updateConfig(changes) {
    this._config = { ...this._config, ...changes };
    this.dispatchEvent(
      new CustomEvent('config-changed', {
        detail: { config: this._config },
        bubbles: true,
        composed: true,
      })
    );
    this._render();
  }
}

customElements.define('zentrol-card-editor', ZentrolCardEditor);
