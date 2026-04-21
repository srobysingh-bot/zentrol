/**
 * Zentrol Card — AVR (Audio/Video Receiver) Layout
 * Focused on volume, source selection, and basic transport controls
 */

import { ZentrolButton } from '../components/button.js';
import { CustomButtons } from '../features/custom_buttons.js';

const COMMON_SOURCES = [
  { name: 'TV Audio', command: 'TV Audio', icon: 'television' },
  { name: 'HDMI', command: 'HDMI', icon: 'video-input-hdmi' },
  { name: 'Bluetooth', command: 'Bluetooth', icon: 'bluetooth' },
  { name: 'AUX', command: 'AUX1', icon: 'audio-input-stereo-minijack' },
  { name: 'Tuner', command: 'Tuner', icon: 'radio' },
  { name: 'Phono', command: 'Phono', icon: 'album' },
];

export class AVRLayout {
  static render(opts = {}) {
    const { isOn = false, capabilities = {}, customButtons, sources } = opts;
    const cap = { power: true, volume: true, mute: true, source_select: true, media_controls: true, ...capabilities };

    const sourceList = sources || COMMON_SOURCES;
    const sourceButtons = sourceList.map((src) =>
      ZentrolButton.render({
        command: src.command,
        icon: src.icon || 'audio-input-stereo-minijack',
        label: src.name,
        variant: 'app',
        size: 'medium',
      })
    ).join('');

    return `
      <!-- Power -->
      ${cap.power ? `
      <div class="zentrol-section">
        <div class="zentrol-row">
          ${ZentrolButton.render({ command: 'power', icon: 'power', variant: 'power', size: 'large', isOn })}
        </div>
      </div>` : ''}

      ${cap.volume ? `
      <!-- Volume -->
      <div class="zentrol-section">
        <div class="zentrol-section-label">Volume</div>
        <div class="zentrol-row">
          ${ZentrolButton.render({ command: 'volume_down', icon: 'volume_down', size: 'large' })}
          ${cap.mute ? ZentrolButton.render({ command: 'mute', icon: 'mute', variant: 'accent', size: 'medium' }) : ''}
          ${ZentrolButton.render({ command: 'volume_up', icon: 'volume_up', size: 'large' })}
        </div>
      </div>` : ''}

      ${cap.source_select ? `
      <!-- Sources -->
      <div class="zentrol-section">
        <div class="zentrol-section-label">Input Source</div>
        <div class="zentrol-row" style="flex-wrap:wrap;">
          ${sourceButtons}
        </div>
      </div>` : ''}

      ${cap.media_controls ? `
      <!-- Transport Controls -->
      <div class="zentrol-section">
        <div class="zentrol-section-label">Playback</div>
        <div class="zentrol-row">
          ${ZentrolButton.render({ command: 'previous', icon: 'rewind', size: 'small' })}
          ${ZentrolButton.render({ command: 'play_pause', icon: 'play', variant: 'accent', size: 'medium' })}
          ${ZentrolButton.render({ command: 'next', icon: 'fast_forward', size: 'small' })}
        </div>
      </div>` : ''}

      ${CustomButtons.render(customButtons)}
    `;
  }

  static get styles() {
    return '';
  }
}
