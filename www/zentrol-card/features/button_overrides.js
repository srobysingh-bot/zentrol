/**
 * Zentrol Card — Button Overrides Feature
 * Allows users to override button behavior per-command
 */

export class ButtonOverrides {
  /**
   * Apply overrides to a command.
   * @param {string} command - The original command
   * @param {object} overrides - Override map from card config
   *   { "power": { "service": "switch.toggle", "entity_id": "switch.tv_power" } }
   * @returns {object|null} Override config or null
   */
  static getOverride(command, overrides) {
    if (!overrides || typeof overrides !== 'object') return null;
    return overrides[command] || null;
  }

  /**
   * Execute an override action via hass service call.
   * @param {object} hass - HA hass object
   * @param {object} override - Override config
   */
  static async executeOverride(hass, override) {
    if (!override || !override.service) return;

    const [domain, action] = override.service.split('.');
    const data = { ...override };
    delete data.service;

    await hass.callService(domain, action, data);
  }
}
