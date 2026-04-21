/**
 * Zentrol Card — TV Layout
 * Standard TV remote: power, volume, channels, d-pad, media
 */

import { ZentrolButton } from '../components/button.js';
import { AppLaunchers } from '../features/app_launchers.js';
import { CustomButtons } from '../features/custom_buttons.js';

export class TVLayout {
  static render(opts = {}) {
    const { isOn = false, capabilities = {}, customButtons, apps } = opts;
    const cap = { power: true, volume: true, mute: true, navigation: true, media_controls: true, apps: false, source_select: false, ...capabilities };

    return `
      <!-- Power & Settings -->
      <div class="zentrol-section">
        <div class="zentrol-row">
          ${cap.power ? ZentrolButton.render({ command: 'power', icon: 'power', variant: 'power', size: 'medium', isOn }) : ''}
          <div style="flex:1;"></div>
          ${cap.source_select ? ZentrolButton.render({ command: 'input_source', icon: 'video-input-hdmi', size: 'medium' }) : ''}
          ${ZentrolButton.render({ command: 'settings', icon: 'settings', size: 'medium' })}
        </div>
      </div>

      ${cap.volume ? `
      <!-- Volume & Channel -->
      <div class="zentrol-section">
        <div class="zentrol-row" style="justify-content:space-between;padding:0 16px;">
          <div style="display:flex;flex-direction:column;align-items:center;gap:4px;">
            <div class="zentrol-section-label">Volume</div>
            ${ZentrolButton.render({ command: 'volume_up', icon: 'volume_up', size: 'medium' })}
            ${cap.mute ? ZentrolButton.render({ command: 'mute', icon: 'mute', size: 'small' }) : ''}
            ${ZentrolButton.render({ command: 'volume_down', icon: 'volume_down', size: 'medium' })}
          </div>

          <div style="display:flex;flex-direction:column;align-items:center;gap:4px;">
            <div class="zentrol-section-label">Channel</div>
            ${ZentrolButton.render({ command: 'channel_up', icon: 'up', size: 'medium' })}
            <div style="height:40px;"></div>
            ${ZentrolButton.render({ command: 'channel_down', icon: 'down', size: 'medium' })}
          </div>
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
      </div>

      <!-- System Buttons -->
      <div class="zentrol-section">
        <div class="zentrol-row">
          ${ZentrolButton.render({ command: 'home', icon: 'home', size: 'medium' })}
          ${ZentrolButton.render({ command: 'back', icon: 'back', size: 'medium' })}
          ${ZentrolButton.render({ command: 'menu', icon: 'menu', size: 'medium' })}
        </div>
      </div>` : ''}

      ${cap.media_controls ? `
      <!-- Media -->
      <div class="zentrol-section">
        <div class="zentrol-section-label">Media</div>
        <div class="zentrol-row">
          ${ZentrolButton.render({ command: 'rewind', icon: 'rewind', size: 'small' })}
          ${ZentrolButton.render({ command: 'play_pause', icon: 'play', variant: 'accent', size: 'medium' })}
          ${ZentrolButton.render({ command: 'fast_forward', icon: 'fast_forward', size: 'small' })}
        </div>
      </div>` : ''}

      ${cap.apps ? AppLaunchers.render(apps) : ''}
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
