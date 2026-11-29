/* Pure transport/selection guards shared by the viewer and authoring UI. */
'use strict';
(function (root) {
  function isCurrentReply(reply, documentId, version) {
    return reply.documentId === documentId && reply.documentVersion === version;
  }

  function textareaOffset(source, characterOffset) {
    // Python counts Unicode characters; textarea counts UTF-16 and normalizes CRLF/CR.
    return Array.from(source).slice(0, characterOffset).join('').replace(/\r\n?/g, '\n').length;
  }

  function canExport(state) {
    return !state.busy && state.authorMode && !state.dirty && !state.pending &&
      !!state.ast && typeof state.generatedSource === 'string' && state.source === state.generatedSource;
  }

  const api = {isCurrentReply, textareaOffset, canExport};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DSLWorkspace = api;
})(typeof window === 'undefined' ? globalThis : window);
