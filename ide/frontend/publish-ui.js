'use strict';
// Confirmation holds a snapshot; the server validates again before saving it.
let publicationCandidate=null;
function publicationReady(){return !!computer()&&!!source&&(!authorMode||(!authorDirty&&!componentPending));}
function samePublication(){return publicationReady()&&publicationCandidate&&JSON.stringify(publicationCandidate)===JSON.stringify(validationPayload());}
window.publicationControls=()=>{
  $('publish-computer').disabled=busy||!publicationReady();
  $('confirm-publish').disabled=busy||!samePublication();
};
window.invalidatePublication=()=>{publicationCandidate=null;$('publish-dialog').close();$('publication-status').textContent='';};
$('publish-dialog').addEventListener('close',()=>{publicationCandidate=null;window.publicationControls();});
$('publish-computer').onclick=async()=>{
  if(busy||!publicationReady())return;
  await $('validate').onclick();
  if(!lastValidatedPublication||!publicationReady())return;
  const {payload,result}=lastValidatedPublication;
  if(JSON.stringify(payload)!==JSON.stringify(validationPayload()))return;
  await job(async()=>{
    const caps=await api('capabilities');
    if(caps.validationOptions.catalogs.find(c=>c.id===payload.catalogId)?.backend!=='json'){
      throw new Error('Publication requires a JSON catalog. Select its JSON revision, then validate and publish again.');
    }
    if(!publicationReady()||JSON.stringify(payload)!==JSON.stringify(validationPayload()))return;
    publicationCandidate=structuredClone(payload);
    $('publication-error').textContent='';
    if(!$('publication-id').value)$('publication-id').value=payload.computer.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'').slice(0,64);
    $('publication-summary').textContent=JSON.stringify({computer:payload.computer,catalog:payload.catalogId,typeProfile:payload.typeProfileId,mode:payload.mode,completion:result.completion?.status||'not checked',selections:payload.selections},null,2);
    window.openEditorDialog('publish-dialog');
  });
};
$('confirm-publish').onclick=()=>job(async()=>{
  if(!samePublication())throw new Error('The source or settings changed. Validate & publish again.');
  const modelId=$('publication-id').value,rawVersion=$('publication-version').value;
  if(!/^[a-z0-9][a-z0-9-]{0,63}$/.test(modelId)||!/^\d+$/.test(rawVersion)||Number(rawVersion)<1||Number(rawVersion)>1000000){
    $('publication-error').textContent='Use a lowercase ID with letters, digits or hyphens (1–64 characters), and a version from 1 to 1000000.';return;
  }
  const request={...structuredClone(publicationCandidate),modelId,modelVersion:Number(rawVersion)};
  $('publication-error').textContent='Publishing…';
  try{
    const result=await api('computer-models/publish',request);
    $('publish-dialog').close();
    $('publication-status').textContent=`Published ${result.id} v${result.version}. Stored locally in data/published_models/${result.id}/v${result.version}/. To use it on the website, set DSL_MODEL_ID to ${result.id} and DSL_MODEL_VERSION to ${result.version}, then restart the website server.`;
    notice('Computer version published. Save project separately to keep your editable draft.');
  }catch(error){
    $('publication-error').textContent=error.message.includes('MODEL_VERSION_EXISTS')?'That version already exists. Choose a new version; existing versions are never overwritten.':
      error.message+' '+(error.details?.diagnostics||[]).map(d=>d.message||d.code).join('; ');
    notice('Publication was not confirmed. Review the dialog error. If the connection was interrupted, check the versions endpoint before retrying.',true);
  }
});
