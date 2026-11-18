# Local starter catalog

Created and imported on 2026-11-18 (America/Managua).

**Synthetic sample products, not verified manufacturer products or purchase advice.**
All model names start with SAMPLE, IDs with sample-, and the manufacturer is
Fictional Sample Hardware. Values are deliberately illustrative. No prices or
commercial availability claims are included.

## Contents

| Category | Three examples |
|---|---|
| CPU | A6, A12, B8; two fictional socket families |
| RAM | DDR4 16 GB DIMM, DDR5 32 GB DIMM, DDR5 16 GB SODIMM |
| SSD | NVMe 500 GB, NVMe 1000 GB, SATA 2000 GB |
| HDD | SATA 1000, 2000 and 4000 GB |
| GPU | Discrete 6, 12 and 24 GB VRAM examples |
| Fan | 80, 120 and 140 mm examples |
| Motherboard | A/DDR5 desktop, B/DDR4 desktop, A/DDR5 mobile examples |
| PSU | 450, 650 and 850 W examples |
| Chassis | Compact, tower and large examples |

CPU/RAM/storage/GPU/fans/motherboard come from DSL_Domain_Modeling.pdf pages 2-3.
Chassis/PSU follow the approved migrated workstation example. Fan is the new data
category identifier for the historical document's plural "Fans" concept. Categories
remain data, not lexer keywords. Integrated graphics is represented by the CPU's
IntegratedGraphics flag rather than a separately installable catalog product.

Files: catalog.json contains 27 reusable products; types.json is a matching explicit
property/unit profile; desktop.dsl references one product in each category with eight
illustrative compatibility requirements. The mobile examples are fictional and do
not imply that a real laptop's processor/motherboard is replaceable.

Capacity uses decimal GB (1,000,000,000 bytes). RAM Frequency means clock frequency
in MHz, not advertised transfers per second. GPU TDP is an illustrative power-budget
value used by the existing example convention, not a measured total-system draw.
Fan rotation uses its own rotation_rate dimension, with rpm as canonical unit.

## MongoDB location and use

- Server: localhost:27017
- Database: hardware_dsl
- Collection: catalog_snapshots
- Revision (`_id`): starter-samples-v1

In MongoDB Compass, open that collection and filter by
`{"_id": "starter-samples-v1"}`. The approved snapshot adapter stores the entire
catalog as JSON text in catalog_json: one snapshot document, not 27 product documents.
Use the repository to retrieve products by ID:

```python
from pymongo import MongoClient
from hardware_dsl.catalog.mongo_repository import MongoCatalogRepository
from hardware_dsl.domain.type_profile import load_type_profile

with MongoClient('mongodb://localhost:27017', timeoutMS=5000) as client:
    catalog = MongoCatalogRepository(
        client['hardware_dsl']['catalog_snapshots'], 'starter-samples-v1')
print(catalog.get_model('sample-cpu-a6'))
schemas, units = load_type_profile('data/starter/types.json')
```

Type/unit profiles stay local, separate from persisted product specifications. Use
this profile when validating this catalog; the older minimal test profile does not
declare all of these categories/properties. For another machine, load catalog.json
as UTF-8 and call import_catalog with a new revision, following Step 4.7 documentation.
Never overwrite this revision to change products; publish a new revision explicitly.

## Verification and limits

Python 3.11 verification passed: all 27 models loaded and type/unit validated; the
example resolved and materialized nine instances; all eight requirements passed.
After insertion, a second MongoDB client exported identical text and matched all 27
records and category definitions against the JSON repository.

The example remains a draft with no completion profile. These checks do not establish
physical build completeness: BIOS/chipset, connectors, memory limits, drive bays,
cooling and all other undeclared rules still need curated data/constraints. No frozen
specification, existing source/test code or earlier catalog revision was changed.
This is catalog seeding under Step 4.7; Step 4.8 has not begun.
