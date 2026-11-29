'use strict';
// Pure conversion: catalog products and local component instances remain distinct.
(function(root) {
  const author = typeof module !== 'undefined' && module.exports ? require('./author.js') : root.DSLAuthor;
  function component(model, name, existingNames) {
    author.identifier(name);
    author.identifier(model.category);
    if (existingNames.includes(name)) throw new Error('A component already uses that instance name.');
    if (typeof model.id !== 'string' || !model.id) throw new Error('Product has no catalog ID.');
    author.quoted(model.id);
    return {category:model.category, name, properties:[{name:'ModelRef',type:'string',value:model.id,unit:''}]};
  }
  const api = {component};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DSLPicker = api;
})(typeof window === 'undefined' ? globalThis : window);
