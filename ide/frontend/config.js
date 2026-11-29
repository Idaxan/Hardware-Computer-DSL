/* Editor configuration schema; semantic materialization remains in Python. */
'use strict';
(function(root) {
  function shape(value, keys) {
    if (!value || typeof value !== 'object' || Array.isArray(value) ||
        Object.keys(value).length !== keys.length || keys.some(k => !Object.hasOwn(value, k))) {
      throw new Error('Unsupported configuration fields.');
    }
  }
  function list(value) {
    if (!Array.isArray(value)) throw new Error('Configuration lists must be arrays.');
    return value;
  }
  function text(value, h) {
    if (typeof value !== 'string' || value.includes('\r')) throw new Error('Configuration text must use LF line endings.');
    h.quoted(value); return value;
  }
  function integer(value, positive) {
    if (typeof value !== 'string' || !/^(0|[1-9][0-9]*)$/.test(value) ||
        value.length > 128 || (positive && value === '0')) {
      throw new Error(positive ? 'Quantity must be a positive integer.' : 'Selection limits must be nonnegative integers.');
    }
    return value;
  }
  function clean(groups, h) {
    const groupNames = new Set();
    return list(groups).map(g => {
      shape(g, ['name','minSelections','maxSelections','options']);
      const name = h.identifier(text(g.name,h));
      if (groupNames.has(name)) throw new Error('Duplicate configuration group name.');
      groupNames.add(name);
      const optionNames = new Set();
      const options = list(g.options).map(o => {
        shape(o,['name','components']);
        const optionName = h.identifier(text(o.name,h));
        if (optionNames.has(optionName)) throw new Error('Duplicate option name.');
        optionNames.add(optionName);
        const components = list(o.components).map(c => {
          shape(c,['modelRef','quantity','instancePrefix']);
          const modelRef = text(c.modelRef,h), instancePrefix = text(c.instancePrefix,h);
          if (!modelRef.trim()) throw new Error('Choose a catalog product or enter a ModelRef for every bundle entry.');
          if (instancePrefix) h.identifier(instancePrefix);
          return {modelRef,quantity:integer(c.quantity,true),instancePrefix};
        });
        if (!components.length) throw new Error('An option needs at least one bundle entry.');
        return {name:optionName,components};
      });
      const minSelections = integer(g.minSelections,false), maxSelections = integer(g.maxSelections,false);
      if (!options.length || BigInt(minSelections) > BigInt(maxSelections) || BigInt(maxSelections) > BigInt(options.length)) {
        throw new Error('Use 0 ≤ minimum ≤ maximum ≤ option count, with at least one option.');
      }
      return {name,minSelections,maxSelections,options};
    });
  }
  function lines(groups, h) {
    return clean(groups,h).flatMap(g => [
      `    Config ${g.name} {`,
      `        minSelections: ${g.minSelections}`, `        maxSelections: ${g.maxSelections}`,
      ...g.options.flatMap(o => [ `        ${o.name} {`, '            Components: [',
        ...o.components.map((c,i) => '                { ModelRef: '+h.quoted(c.modelRef)+
          ', Quantity: '+c.quantity+(c.instancePrefix ? ', InstancePrefix: '+h.quoted(c.instancePrefix) : '')+
          ' }'+(i < o.components.length-1 ? ',' : '')),
        '            ]', '        }']), '    }']);
  }
  const api = {clean,lines};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DSLConfig = api;
})(typeof window === 'undefined' ? globalThis : window);
