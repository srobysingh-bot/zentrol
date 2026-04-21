/**
 * Zentrol Card — Reusable Button Component
 * Icon, label, ripple effect, haptic feedback, service call dispatch
 */

export class ZentrolButton {
  /**
   * Render a button element.
   * @param {object} opts - Button options
   * @param {string} opts.command - Command to send
   * @param {string} opts.icon - Icon name (MDI or custom SVG key)
   * @param {string} [opts.label] - Optional label text
   * @param {string} [opts.size] - 'small' | 'medium' | 'large'
   * @param {string} [opts.variant] - 'default' | 'power' | 'accent' | 'app'
   * @param {string} [opts.color] - Custom color override
   * @param {number} [opts.iconSize] - Icon size in px
   * @returns {string} HTML string
   */
  static render(opts) {
    const {
      command,
      icon,
      label = '',
      size = 'medium',
      variant = 'default',
      color = '',
      iconSize = 24,
      isOn = false,
    } = opts;

    const { renderIcon } = window.__zentrolIcons || {};
    const iconHtml = renderIcon ? renderIcon(icon, iconSize) : `<ha-icon icon="mdi:${icon}"></ha-icon>`;

    const colorStyle = color ? `color: ${color};` : '';
    const onClass = (variant === 'power' && isOn) ? ' on' : '';

    return `
      <button
        class="zentrol-btn zentrol-btn--${size} zentrol-btn--${variant}${onClass}"
        data-command="${command}"
        style="${colorStyle}"
        title="${label || command}"
      >
        <span class="zentrol-btn__icon">${iconHtml}</span>
        ${label ? `<span class="zentrol-btn__label">${label}</span>` : ''}
        <span class="zentrol-btn__ripple"></span>
      </button>
    `;
  }

  /**
   * Get the CSS for buttons.
   */
  static get styles() {
    return `
      .zentrol-btn {
        position: relative;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-direction: column;
        gap: 4px;
        border: 1px solid var(--zentrol-btn-border);
        background: var(--zentrol-btn-bg);
        color: var(--zentrol-btn-text);
        cursor: pointer;
        border-radius: var(--zentrol-btn-radius);
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
        overflow: hidden;
        user-select: none;
        -webkit-tap-highlight-color: transparent;
        outline: none;
        padding: 0;
      }

      .zentrol-btn:hover {
        background: var(--zentrol-btn-hover);
        transform: translateY(-1px);
      }

      .zentrol-btn:active {
        background: var(--zentrol-btn-active);
        transform: scale(0.93);
      }

      .zentrol-btn--small {
        width: 40px;
        height: 40px;
        border-radius: 10px;
      }

      .zentrol-btn--medium {
        width: 52px;
        height: 52px;
      }

      .zentrol-btn--large {
        width: 64px;
        height: 64px;
        border-radius: 16px;
      }

      .zentrol-btn--power {
        background: rgba(239, 68, 68, 0.15);
        border-color: rgba(239, 68, 68, 0.3);
        color: #ef4444;
      }

      .zentrol-btn--power:hover {
        background: rgba(239, 68, 68, 0.25);
      }

      .zentrol-btn--power.on {
        background: rgba(74, 222, 128, 0.15);
        border-color: rgba(74, 222, 128, 0.3);
        color: #4ade80;
      }

      .zentrol-btn--accent {
        background: var(--zentrol-accent);
        border-color: transparent;
        color: white;
        box-shadow: 0 4px 14px var(--zentrol-accent-glow);
      }

      .zentrol-btn--accent:hover {
        filter: brightness(1.1);
        box-shadow: 0 6px 20px var(--zentrol-accent-glow);
      }

      .zentrol-btn--app {
        width: auto;
        min-width: 52px;
        height: 44px;
        padding: 0 12px;
        border-radius: 10px;
        flex-direction: row;
        gap: 6px;
      }

      .zentrol-btn__icon {
        display: flex;
        align-items: center;
        justify-content: center;
        pointer-events: none;
      }

      .zentrol-btn__icon svg {
        width: 100%;
        height: 100%;
      }

      .zentrol-btn__label {
        font-size: 10px;
        font-weight: 500;
        letter-spacing: 0.5px;
        pointer-events: none;
        white-space: nowrap;
      }

      .zentrol-btn__ripple {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.3);
        width: 20px;
        height: 20px;
        pointer-events: none;
        transform: scale(0);
        opacity: 0;
      }

      .zentrol-btn__ripple.active {
        animation: zentrol-ripple 0.5s ease-out;
      }
    `;
  }

  /**
   * Attach event listeners to all buttons in a container.
   * @param {HTMLElement} container
   * @param {Function} onCommand - Callback(command)
   */
  static attachListeners(container, onCommand) {
    const buttons = container.querySelectorAll('.zentrol-btn');
    buttons.forEach((btn) => {
      btn.addEventListener('click', (e) => {
        const command = btn.dataset.command;
        if (!command) return;

        // Ripple effect
        const ripple = btn.querySelector('.zentrol-btn__ripple');
        if (ripple) {
          const rect = btn.getBoundingClientRect();
          ripple.style.left = `${e.clientX - rect.left - 10}px`;
          ripple.style.top = `${e.clientY - rect.top - 10}px`;
          ripple.classList.remove('active');
          void ripple.offsetWidth; // reflow
          ripple.classList.add('active');
        }

        // Haptic feedback
        if (navigator.vibrate) {
          navigator.vibrate(15);
        }

        // Fire command
        onCommand(command);
      });
    });
  }
}
