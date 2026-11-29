/* Guided comparisons only. Semantic evaluation belongs to the Python engine. */
'use strict';
(function(root) {
  const operators = ['==','!=','<','<=','>','>=','contains','in'];
  function shape(v, keys) {
    if (!v || typeof v !== 'object' || Array.isArray(v) || Object.keys(v).length !== keys.length ||
        keys.some(k=>!Object.hasOwn(v,k))) throw new Error('Unsupported rule fields.');
  }
  function list(v) { if (!Array.isArray(v)) throw new Error('Rule lists must be arrays.'); return v; }
  function text(v,h) {
    if (typeof v !== 'string' || v.includes('\r')) throw new Error('Rule text must use LF line endings.');
    h.quoted(v); return v;
  }
  function operand(v,h) {
    shape(v,['type','value','unit']);
    const result = {type:text(v.type,h),value:text(v.value,h),unit:text(v.unit,h)};
    if (result.type !== 'number' && result.unit) throw new Error('Only numeric operands can have units.');
    if (result.type === 'reference') {
      const parts = result.value.split('.');
      if (parts.length < 2) throw new Error('Use a dotted reference, such as MainCPU.Socket.');
      parts.forEach(h.identifier);
    } else {
      if (result.type === 'null' && result.value !== '') throw new Error('Null operands must have an empty value.');
      h.scalar(result);
    }
    return result;
  }
  function requirement(v,h) {
    shape(v,['kind','left','operator','right','message']);
    if (v.kind !== 'require' || !operators.includes(v.operator)) throw new Error('Unsupported comparison operator.');
    return {kind:'require',left:operand(v.left,h),operator:v.operator,right:operand(v.right,h),message:text(v.message,h)};
  }
  function clean(v,h) {
    shape(v,['rulesets','blocks']);
    const names = new Set();
    const rulesets = list(v.rulesets).map(r=>{
      shape(r,['name','requirements']);
      const name = h.identifier(text(r.name,h));
      if (names.has(name)) throw new Error('Duplicate ruleset name.');
      names.add(name);
      const requirements = list(r.requirements).map(x=>requirement(x,h));
      if (!requirements.length) throw new Error('A ruleset needs at least one requirement.');
      return {name,requirements};
    });
    const blocks = list(v.blocks).map(block=>list(block).map(item=>{
      if (item?.kind === 'require') return requirement(item,h);
      shape(item,['kind','ruleset']);
      if (item.kind !== 'apply') throw new Error('Unsupported constraint entry.');
      // Existence and active references are checked by Python, not guessed here.
      return {kind:'apply',ruleset:h.identifier(text(item.ruleset,h))};
    }));
    return {rulesets,blocks};
  }
  function value(v,h) { return v.type === 'reference' ? v.value : h.scalar(v); }
  function requireLine(r,h) { return `require ${value(r.left,h)} ${r.operator} ${value(r.right,h)} else ${h.quoted(r.message)}`; }
  function emit(v,h) {
    const data = clean(v,h);
    return {
      declarations:data.rulesets.flatMap(r=>[`Ruleset ${r.name} {`,...r.requirements.map(x=>'    '+requireLine(x,h)),'}']),
      blocks:data.blocks.flatMap(block=>['    Constraints {',...block.map(x=>'        '+(x.kind === 'apply' ? 'apply '+x.ruleset : requireLine(x,h))),'    }'])
    };
  }
  const api = {clean,emit,operators};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DSLRules = api;
})(typeof window === 'undefined' ? globalThis : window);
