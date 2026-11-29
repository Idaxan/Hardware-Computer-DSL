/* Portable editor documents. This is NOT an AST or validation-result transport. */
'use strict';
(function (root) {
  const author = typeof module !== 'undefined' && module.exports ? require('./author.js') : root.DSLAuthor;
  const config = typeof module !== 'undefined' && module.exports ? require('./config.js') : root.DSLConfig;
  const rules = typeof module !== 'undefined' && module.exports ? require('./rules.js') : root.DSLRules;
  const MAX_BYTES = 1048576;
  function shape(value, keys) {
    if (!value || typeof value !== 'object' || Array.isArray(value) ||
        Object.keys(value).length !== keys.length || keys.some(k => !Object.hasOwn(value, k))) {
      throw new Error('Unsupported project fields or structure.');
    }
  }
  function text(value) {
    if (typeof value !== 'string' || value.includes('\r')) throw new Error('Project text must be a string with LF line endings.');
    author.quoted(value); // Reject unpaired surrogates, even in otherwise unused fields.
    return value;
  }
  function list(value) {
    if (!Array.isArray(value)) throw new Error('Project components/properties must be arrays.');
    return value;
  }
  function validate(project) {
    shape(project, ['format', 'version', 'draft']);
    if (project.format !== 'hardware-dsl-project' || ![1,2,3].includes(project.version)) throw new Error('Unsupported project format or version.');
    const draft = project.draft;
    const keys = ['modelType','name','components'];
    if (project.version >= 2) keys.push('groups');
    if (project.version >= 3) keys.push('rules');
    shape(draft, keys);
    const clean = {modelType: text(draft.modelType), name: text(draft.name), components: list(draft.components).map(c => {
      shape(c, ['category', 'name', 'properties']);
      return {category: text(c.category), name: text(c.name), properties: list(c.properties).map(p => {
        shape(p, ['name', 'type', 'value', 'unit']);
        const property = {name: text(p.name), type: text(p.type), value: text(p.value), unit: text(p.unit)};
        if (property.type !== 'number' && property.unit) throw new Error('Only numeric properties can have units.');
        return property;
      })};
    })};
    if (project.version >= 2) clean.groups = config.clean(draft.groups,author);
    if (project.version >= 3) clean.rules = rules.clean(draft.rules,author);
    author.generate(clean); // Identifiers, duplicates, scalars, source size; NOT hardware validity.
    return clean;
  }
  function decode(contents) {
    if (typeof contents !== 'string' || new TextEncoder().encode(contents).length > MAX_BYTES) throw new Error('Project exceeds the 1 MiB limit.');
    let project;
    try { project = JSON.parse(contents); } catch { throw new Error('Project is not valid JSON.'); }
    return validate(project);
  }
  function encode(draft) {
    const version = Object.hasOwn(draft,'rules') ? 3 : Object.hasOwn(draft,'groups') ? 2 : 1;
    const clean = validate({format: 'hardware-dsl-project', version, draft});
    // Fixed-only documents remain usable by version-1 readers.
    const savedVersion = clean.rules && (clean.rules.rulesets.length || clean.rules.blocks.length) ? 3 : clean.groups?.length ? 2 : 1;
    if (savedVersion < 3) delete clean.rules;
    if (savedVersion < 2) delete clean.groups;
    const contents = JSON.stringify({format: 'hardware-dsl-project', version: savedVersion, draft: clean}, null, 2) + '\n';
    if (new TextEncoder().encode(contents).length > MAX_BYTES) throw new Error('Project exceeds the 1 MiB limit.');
    return contents;
  }
  const api = {encode, decode, MAX_BYTES};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DSLProject = api;
})(typeof window === 'undefined' ? globalThis : window);
