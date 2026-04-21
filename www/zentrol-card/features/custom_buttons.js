/**
 * Zentrol Card — Custom Buttons Feature
 * Renders user-defined custom buttons from card config
 */

import { ZentrolButton } from '../components/button.js';
import { ZentrolGrid } from '../components/grid.js';

export class CustomButtons {
  /**
   * Render custom buttons section.
   * @param {Array} buttons - Array of button configs from card YAML
   *   Each: { name, icon, command, color? }
   * @returns {string} HTML
   */
  static render(buttons) {
    if (!buttons || buttons.length === 0) return '';

    const btnHtml = buttons.map((btn) => {
      return ZentrolButton.render({
        command: btn.command || btn.name.toLowerCase().replace(/\s+/g, '_'),
        icon: btn.icon || 'gesture-tap-button',
        label: btn.name,
        variant: 'default',
        size: 'medium',
        color: btn.color || '',
      });
    }).join('');

    return `
      <div class="zentrol-section">
        <div class="zentrol-section-label">Custom</div>
        ${ZentrolGrid.renderRow({ content: btnHtml, gap: '8px' })}
      </div>
    `;
  }

  static get styles() {
    return '';
  }
}
