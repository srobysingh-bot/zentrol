/**
 * Zentrol Card — App Launcher Feature
 * App launcher row with branded icons for Netflix, YouTube, etc.
 */

import { ZentrolButton } from '../components/button.js';
import { ZentrolGrid } from '../components/grid.js';

const DEFAULT_APPS = [
  { name: 'Netflix', icon: 'netflix', command: 'netflix', color: '#E50914' },
  { name: 'YouTube', icon: 'youtube', command: 'youtube', color: '#FF0000' },
  { name: 'Prime', icon: 'prime_video', command: 'prime_video', color: '#00A8E1' },
  { name: 'Disney+', icon: 'disney_plus', command: 'disney_plus', color: '#113CCF' },
  { name: 'Spotify', icon: 'spotify', command: 'spotify', color: '#1DB954' },
  { name: 'Plex', icon: 'plex', command: 'plex', color: '#E5A00D' },
  { name: 'Kodi', icon: 'kodi', command: 'kodi', color: '#2196F3' },
];

export class AppLaunchers {
  /**
   * Render app launcher section.
   * @param {Array} [customApps] - Optional override from card config
   * @returns {string} HTML
   */
  static render(customApps) {
    const apps = customApps || DEFAULT_APPS;

    const btnHtml = apps.map((app) => {
      return ZentrolButton.render({
        command: app.command || app.name.toLowerCase(),
        icon: app.icon || 'application',
        label: app.name,
        variant: 'app',
        size: 'medium',
        color: app.color || '',
        iconSize: 20,
      });
    }).join('');

    return `
      <div class="zentrol-section">
        <div class="zentrol-section-label">Apps</div>
        ${ZentrolGrid.renderRow({ content: btnHtml, gap: '6px' })}
      </div>
    `;
  }

  static get styles() {
    return '';
  }
}
