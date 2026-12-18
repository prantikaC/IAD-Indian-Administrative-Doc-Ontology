# External vocabularies: sources and licences

IADO does not import these vocabularies: `iado-align.ttl` declares the external terms it uses. The checker
(`iado/scripts/check_iado.py`) merges the full vocabularies only for two optional checks: the OWL 2 DL profile
of IADO merged with each vocabulary, and HermiT consistency of core + align + the vocabularies. Five are
included here, unmodified, as downloaded from their ontology IRIs. They are not covered by IADO's licences:
each stays under its own licence, given below. The SHA-256 identifies the copy used for the reported results.

| file | vocabulary | ontology IRI | version | licence | SHA-256 |
|---|---|---|---|---|---|
| eli.owl | ELI ontology, Publications Office of the European Union | http://data.europa.eu/eli/ontology# | 1.5 | CC BY 4.0 (see note 1) | `35bba63a0945e089817ddeb25512d31bfa101344282a4dfbce58e92ad756111c` |
| prov-o.ttl | PROV-O, W3C | http://www.w3.org/ns/prov# | Recommendation 2013-04-30 | W3C Document License (see note 2) | `7d203989f67b38bca572253942acc5a1bf24ce3ccfece16f072dcb4be2b79a96` |
| org.ttl | The Organization Ontology, W3C | http://www.w3.org/ns/org# | 0.8 | PDDL 1.0, as stated in the file (`dct:license`) | `3e01f89a17475a88f8b1606ca0fae04800d34dbbf93adc6db12dc30929848729` |
| qudt.ttl | QUDT schema, QUDT.org | http://qudt.org/schema/qudt | | CC BY 4.0, as stated in the file (`dcterms:rights`), with the UCUM notice in the file (see note 3) | `805acda0ba422de7f9d35c02bc87e065834794a7ad7478fab07bbbb6daf0bf30` |
| skos.rdf | SKOS, W3C | http://www.w3.org/2004/02/skos/core | Recommendation 2009-08-18 | W3C Document License (see note 2) | `e79633b8d0564816cee8a99f5c9acf9a0e6fc7257c7209acd684ecad53a89dd6` |

Not included: **DUL.owl**, DOLCE+DnS Ultralite, http://www.ontologydesignpatterns.org/ont/dul/DUL.owl,
version 4.3, SHA-256 `0c4f7811e868aa6822bf9ead318447bcd15ca9e295341f2f9b231d32521923ab`. We could not
confirm its licence, so it is not redistributed. To include it in the checks, download it from its IRI into
this folder (or into a folder given with `--external DIR`). Without it the checker merges the other five and
says in the report that DUL was not merged.

Notes

1. ELI: the file states no licence. The Publications Office of the European Union reuses its content under
   CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/; see
   https://op.europa.eu/en/web/about-us/legal-notices/publications-office-of-the-european-union-copyright).
   Source: ELI ontology, Publications Office of the European Union, http://data.europa.eu/eli/ontology.
   No changes were made.
2. PROV-O and SKOS: Copyright © 2013 (PROV-O) and © 2009 (SKOS) World Wide Web Consortium,
   https://www.w3.org/copyright/document-license-2023/. Status: W3C Recommendations. Original documents:
   PROV-O, https://www.w3.org/TR/2013/REC-prov-o-20130430/ (namespace document http://www.w3.org/ns/prov#);
   SKOS Reference, https://www.w3.org/TR/2009/REC-skos-reference-20090818/ (namespace document
   http://www.w3.org/2004/02/skos/core). The files are unmodified copies of the namespace documents.
3. QUDT: Attribution to QUDT.org, https://qudt.org. The file includes material from the UCUM table, copyright
   © 1995-2009 Regenstrief Institute, Inc. and The UCUM Organization, under the UCUM license at
   https://unitsofmeasure.org; the full notice is kept unchanged in the file.
