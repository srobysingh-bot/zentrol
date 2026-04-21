/**
 * Zentrol Card — Grid Component
 * CSS Grid wrapper for layout sections
 */

export class ZentrolGrid {
  /**
   * Render a grid container.
   * @param {object} opts
   * @param {string} opts.id - Grid ID
   * @param {string} opts.content - Inner HTML content
   * @param {number} [opts.columns] - Number of columns
   * @param {string} [opts.gap] - CSS gap value
   * @param {string} [opts.align] - Alignment
   * @returns {string} HTML string
   */
  static render(opts) {
    const {
      id = '',
      content,
      columns = 3,
      gap = '8px',
      align = 'center',
    } = opts;

    return `
      <div
        class="zentrol-grid"
        ${id ? `id="${id}"` : ''}
        style="
          display: grid;
          grid-template-columns: repeat(${columns}, 1fr);
          gap: ${gap};
          justify-items: ${align};
          align-items: center;
        "
      >
        ${content}
      </div>
    `;
  }

  /**
   * Render a row (flex-based).
   */
  static renderRow(opts) {
    const {
      content,
      gap = '8px',
      justify = 'center',
    } = opts;

    return `
      <div class="zentrol-row" style="display:flex;align-items:center;justify-content:${justify};gap:${gap};flex-wrap:wrap;">
        ${content}
      </div>
    `;
  }

  /**
   * Get the CSS for grids.
   */
  static get styles() {
    return `
      .zentrol-grid {
        width: 100%;
      }

      .zentrol-row {
        width: 100%;
      }
    `;
  }
}
