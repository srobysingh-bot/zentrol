/**
 * Zentrol Card — Theme & Style System
 * CSS variables, dark/light tokens, glassmorphism effects
 */

export const THEMES = {
  dark: {
    name: 'dark',
    '--zentrol-bg': 'linear-gradient(145deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%)',
    '--zentrol-card-bg': 'rgba(255, 255, 255, 0.05)',
    '--zentrol-card-border': 'rgba(255, 255, 255, 0.1)',
    '--zentrol-text': '#e0e0e0',
    '--zentrol-text-secondary': '#a0a0a0',
    '--zentrol-btn-bg': 'rgba(255, 255, 255, 0.08)',
    '--zentrol-btn-hover': 'rgba(255, 255, 255, 0.15)',
    '--zentrol-btn-active': 'rgba(255, 255, 255, 0.22)',
    '--zentrol-btn-text': '#ffffff',
    '--zentrol-btn-border': 'rgba(255, 255, 255, 0.12)',
    '--zentrol-accent': '#6c63ff',
    '--zentrol-accent-glow': 'rgba(108, 99, 255, 0.3)',
    '--zentrol-power-on': '#4ade80',
    '--zentrol-power-off': '#ef4444',
    '--zentrol-dpad-bg': 'rgba(255, 255, 255, 0.06)',
    '--zentrol-dpad-center': '#6c63ff',
    '--zentrol-shadow': '0 8px 32px rgba(0, 0, 0, 0.4)',
    '--zentrol-glass-blur': 'blur(20px)',
    '--zentrol-radius': '16px',
    '--zentrol-btn-radius': '12px',
  },
  light: {
    name: 'light',
    '--zentrol-bg': 'linear-gradient(145deg, #f0f0f3 0%, #e6e9f0 50%, #dfe3ee 100%)',
    '--zentrol-card-bg': 'rgba(255, 255, 255, 0.7)',
    '--zentrol-card-border': 'rgba(0, 0, 0, 0.08)',
    '--zentrol-text': '#2d3748',
    '--zentrol-text-secondary': '#718096',
    '--zentrol-btn-bg': 'rgba(0, 0, 0, 0.04)',
    '--zentrol-btn-hover': 'rgba(0, 0, 0, 0.08)',
    '--zentrol-btn-active': 'rgba(0, 0, 0, 0.14)',
    '--zentrol-btn-text': '#2d3748',
    '--zentrol-btn-border': 'rgba(0, 0, 0, 0.08)',
    '--zentrol-accent': '#6c63ff',
    '--zentrol-accent-glow': 'rgba(108, 99, 255, 0.2)',
    '--zentrol-power-on': '#22c55e',
    '--zentrol-power-off': '#dc2626',
    '--zentrol-dpad-bg': 'rgba(0, 0, 0, 0.04)',
    '--zentrol-dpad-center': '#6c63ff',
    '--zentrol-shadow': '0 8px 32px rgba(0, 0, 0, 0.1)',
    '--zentrol-glass-blur': 'blur(20px)',
    '--zentrol-radius': '16px',
    '--zentrol-btn-radius': '12px',
  },
};

export function getTheme(themeName) {
  return THEMES[themeName] || THEMES.dark;
}

export function applyTheme(element, themeName) {
  const theme = getTheme(themeName);
  Object.entries(theme).forEach(([key, value]) => {
    if (key.startsWith('--')) {
      element.style.setProperty(key, value);
    }
  });
}

export const BASE_STYLES = `
  :host {
    display: block;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }

  .zentrol-card {
    background: var(--zentrol-bg);
    border-radius: var(--zentrol-radius);
    padding: 20px;
    box-shadow: var(--zentrol-shadow);
    backdrop-filter: var(--zentrol-glass-blur);
    -webkit-backdrop-filter: var(--zentrol-glass-blur);
    border: 1px solid var(--zentrol-card-border);
    color: var(--zentrol-text);
    overflow: hidden;
    position: relative;
  }

  .zentrol-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 1px;
    background: linear-gradient(90deg,
      transparent,
      rgba(255, 255, 255, 0.15),
      transparent
    );
  }

  .zentrol-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--zentrol-card-border);
  }

  .zentrol-title {
    font-size: 14px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--zentrol-text-secondary);
  }

  .zentrol-status {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--zentrol-power-off);
    transition: background 0.3s ease;
  }

  .zentrol-status.on {
    background: var(--zentrol-power-on);
    box-shadow: 0 0 8px var(--zentrol-power-on);
  }

  .zentrol-section {
    margin-bottom: 12px;
  }

  .zentrol-section-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--zentrol-text-secondary);
    margin-bottom: 8px;
  }

  .zentrol-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
  }

  @keyframes zentrol-ripple {
    0% { transform: scale(0); opacity: 0.5; }
    100% { transform: scale(2.5); opacity: 0; }
  }

  @keyframes zentrol-press {
    0% { transform: scale(1); }
    50% { transform: scale(0.92); }
    100% { transform: scale(1); }
  }
`;
