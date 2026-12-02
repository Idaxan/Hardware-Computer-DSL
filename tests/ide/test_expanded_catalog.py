"""Expanded records, provenance and IDE discovery; no live network or Mongo needed."""
import json
from pathlib import Path
from itertools import product
from hardware_dsl_ide.registry import default_registry
from hardware_dsl_ide.models import ValidateRequest
from hardware_dsl_ide.validation import validate
from hardware_dsl.parser import parse_program
from hardware_dsl_ide.catalog_admin import load, review, ReviewRequest

ROOT = Path(__file__).resolve().parents[2]
CATALOG = 'managed-json-real-expanded-v2'


def test_expanded_records_are_reviewable_and_preserve_originals():
    r=default_registry()
    draft=load(r,CATALOG)
    result=review(r,ReviewRequest(catalogId=CATALOG,snapshot=draft['snapshot'],document=draft['document'],typeProfileId='real-types'))
    assert result['typeChecked'] and result['modelCount']==24
    old,ids,*_=r.catalog_index('real-json');new,new_ids,*_=r.catalog_index(CATALOG)
    assert len(new_ids)==24 and len(ids)==18
    for id in ids: assert old.get_model(id)==new.get_model(id)
    evidence=json.loads((ROOT/'data/real_hardware/expansion-v2/sources.json').read_text())['models']
    assert set(evidence)==set(new_ids)
    for id in set(new_ids)-set(ids):
        assert evidence[id]['checked_on']=='2026-11-29'
        assert set(evidence[id]['fields'])==set(new.get_model(id).specifications)


def test_new_hardware_passes_declared_demo_rules():
    r=default_registry()
    base=(ROOT/'data/real_hardware/desktop.dsl').read_text()
    for cpu,board,ram in product(['9600x','9700x'],['mag-b650-tomahawk-wifi','b650-gaming-plus-wifi'],['kvr56u46bs8-16','kvr56u46bd8-32']):
        source=base.replace('amd-ryzen-7600','amd-ryzen-'+cpu).replace('msi-pro-b650-p-wifi','msi-'+board).replace('kingston-kvr48u40bs6-8','kingston-'+ram)
        payload=ValidateRequest(documentId='expanded.dsl',documentVersion=1,source=source,computer='RealDesktop',catalogId=CATALOG,typeProfileId='real-types')
        report=validate(parse_program(source,source_id='expanded.dsl'),payload,r)
        assert report['status']=='passed',report
        assert len(report['requirements'])==3
        bad=source.replace('MainCPU.Socket == Board.Socket','MainCPU.Socket != Board.Socket')
        assert validate(parse_program(bad,source_id='expanded.dsl'),payload,r)['status']=='failed'


# Keep historical examples independent of the current IDE defaults.
import pytest
pytestmark = pytest.mark.usefixtures("legacy_resources")
