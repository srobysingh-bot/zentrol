/**
 * Zentrol Card — Simple Layout
 * Minimal remote: power, volume, d-pad, OK/back
 */

import { ZentrolButton } from '../components/button.js';
import { CustomButtons } from '../features/custom_buttons.js';

export class SimpleLayout {
  static render(opts = {}) {
    const { isOn = false, capabilities = {}, customButtons } = opts;
    const cap = { power: true, volume: true, mute: true, navigation: true, ...capabilities };

    return `
      <!-- Power -->
      <div class="zentrol-section">
        <div class="zentrol-row">
          ${cap.power ? ZentrolButton.render({ command: 'power', icon: 'power', variant: 'power', size: 'medium', isOn }) : ''}
          <div style="flex:1;"></div>
          ${cap.navigation ? ZentrolButton.render({ command: 'home', icon: 'home', size: 'medium' }) : ''}
          ${cap.navigation ? ZentrolButton.render({ command: 'back', icon: 'back', size: 'medium' }) : ''}
        </div>
      </div>

      ${cap.volume ? `
      <!-- Volume -->
      <div class="zentrol-section">
        <div class="zentrol-row">
          ${ZentrolButton.render({ command: 'volume_down', icon: 'volume_down', size: 'medium' })}
          ${cap.mute ? ZentrolButton.render({ command: 'mute', icon: 'mute', size: 'small' }) : ''}
          ${ZentrolButton.render({ command: 'volume_up', icon: 'volume_up', size: 'medium' })}
        </div>
      </div>` : ''}

      ${cap.navigation ? `
      <!-- D-Pad -->
      <div class="zentrol-section">
        <div class="zentrol-dpad">
          <div class="zentrol-dpad__row">
            <div class="zentrol-dpad__spacer"></div>
            ${ZentrolButton.render({ command: 'up', icon: 'up', size: 'medium' })}
            <div class="zentrol-dpad__spacer"></div>
          </div>
          <div class="zentrol-dpad__row">
            ${ZentrolButton.render({ command: 'left', icon: 'left', size: 'medium' })}
            ${ZentrolButton.render({ command: 'select', icon: 'select', variant: 'accent', size: 'large' })}
            ${ZentrolButton.render({ command: 'right', icon: 'right', size: 'medium' })}
          </div>
          <div class="zentrol-dpad__row">
            <div class="zentrol-dpad__spacer"></div>
            ${ZentrolButton.render({ command: 'down', icon: 'down', size: 'medium' })}
            <div class="zentrol-dpad__spacer"></div>
          </div>
        </div>
      </div>` : ''}

      ${CustomButtons.render(customButtons)}
    `;
  }

  static get styles() {
    return `
      .zentrol-dpad {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 4px;
        padding: 12px;
        background: var(--zentrol-dpad-bg);
        border-radius: 20px;
      }

      .zentrol-dpad__row {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 4px;
      }

      .zentrol-dpad__spacer {
        width: 52px;
        height: 52px;
      }
    `;
  }
}
