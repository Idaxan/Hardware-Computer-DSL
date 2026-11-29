/* Canonical generation for NEW documents only; imported ASTs never enter here. */
'use strict';
(function (root) {
  const config = typeof module !== 'undefined' && module.exports ? require('./config.js') : root.DSLConfig;
  const rules = typeof module !== 'undefined' && module.exports ? require('./rules.js') : root.DSLRules;
  const reserved = new Set(['Desktop', 'Laptop', 'Server', 'Config', 'Constraints',
    'Ruleset', 'require', 'else', 'apply', 'contains', 'in', 'true', 'false', 'null']);

  function identifier(value) {
    if (typeof value !== 'string' || !/^[A-Za-z_][A-Za-z0-9_]*$/.test(value) || value.trim() !== value || reserved.has(value)) {
      throw new Error(`Invalid or reserved identifier: ${value}`);
    }
    return value;
  }

  function quoted(value) {
    if (typeof value !== 'string') throw new Error('String value required.');
    for (const ch of value) {
      const point = ch.codePointAt(0);
      if (point >= 0xD800 && point <= 0xDFFF) throw new Error('Unpaired Unicode surrogate.');
    }
    return JSON.stringify(value);
  }

  function scalar(property) {
    switch (property.type) {
      case 'string': return quoted(property.value);
      case 'number':
        if (typeof property.value !== 'string' || !/^[+-]?[0-9]+(?:\.[0-9]+)?$/.test(property.value) || property.value.trim() !== property.value) {
          throw new Error('Numbers need decimal digits, optionally a sign and fractional digits; no exponent.');
        }
        return property.value + (property.unit ? ' ' + identifier(property.unit) : '');
      case 'boolean':
        if (!['true', 'false'].includes(property.value)) throw new Error('Boolean must be true or false.');
        return property.value;
      case 'null': return 'null';
      default: throw new Error('Unsupported property type.');
    }
  }

  function generate(draft) {
    if (!['Desktop', 'Laptop', 'Server'].includes(draft.modelType)) throw new Error('Unknown computer type.');
    const ruleSource = rules.emit(draft.rules || {rulesets:[],blocks:[]},{identifier,quoted,scalar});
    const lines = [...ruleSource.declarations,`${draft.modelType} ${quoted(draft.name)} {`];
    const names = new Set();
    for (const component of draft.components) {
      const name = identifier(component.name);
      if (names.has(name)) throw new Error(`Duplicate component name: ${name}`);
      names.add(name);
      lines.push(`    ${identifier(component.category)} ${name} {`);
      const properties = new Set();
      for (const property of component.properties) {
        const key = identifier(property.name);
        if (properties.has(key)) throw new Error(`Duplicate property: ${key}`);
        properties.add(key);
        lines.push(`        ${key}: ${scalar(property)}`);
      }
      lines.push('    }');
    }
    lines.push(...config.lines(draft.groups || [], {identifier,quoted}));
    lines.push(...ruleSource.blocks);
    lines.push('}', '');
    const source = lines.join('\n');
    if (new TextEncoder().encode(source).length > 131072) throw new Error('Generated source exceeds 128 KiB.');
    return source;
  }

  const api = {generate, identifier, quoted, scalar};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DSLAuthor = api;
})(typeof window === 'undefined' ? globalThis : window);
