# IADO derivation rules, part 1, as plain SPARQL updates. Run over the ontology plus the data, repeating
# until nothing new is added. Part 2 (iado-status.ru) then runs once.
# The rules give the picture as known on the run date. "As known on date K" is a query (CQ9), not a rule.
PREFIX iado: <https://w3id.org/iado#>
PREFIX dct:  <http://purl.org/dc/terms/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX tmp:  <urn:iado:tmp:>

# R0 a document's provisions and parts, both ways; a provision stated in a part belongs to the part's document
INSERT { ?r iado:provisionOf ?n . ?n iado:hasProvision ?r . }
WHERE  { { ?n iado:hasProvision ?r } UNION { ?r iado:provisionOf ?n }
         UNION { ?r iado:inPart/iado:partOfDocument ?n } UNION { ?n iado:hasPart ?p . ?r iado:inPart ?p } } ;
INSERT { ?p iado:partOfDocument ?n . ?n iado:hasPart ?p . }
WHERE  { { ?n iado:hasPart ?p } UNION { ?p iado:partOfDocument ?n } } ;

# R1 a provision starts on its own effectiveFrom date; otherwise it takes the document's entryIntoForceDate,
# then its issueDate as an operational fallback. The issue-date fallback is not a determination of legal
# commencement. For a stub the issue date is an upper bound. Adopting and correcting provisions get
# their date from R2, R3. A provision with no end of its own ends on the document's expiry date, if one is given.
INSERT { ?r iado:effectiveFrom ?d . }
WHERE  { ?r iado:provisionOf ?n . ?n iado:entryIntoForceDate ?d .
         FILTER NOT EXISTS { ?r iado:effectiveFrom ?x }
         FILTER NOT EXISTS { ?r iado:adopts ?y }
         FILTER NOT EXISTS { ?r iado:corrects ?z } } ;
INSERT { ?r iado:effectiveFrom ?d . }
WHERE  { ?r iado:provisionOf ?n . ?n iado:issueDate ?d .
         FILTER NOT EXISTS { ?n iado:entryIntoForceDate ?e }
         FILTER NOT EXISTS { ?r iado:effectiveFrom ?x }
         FILTER NOT EXISTS { ?r iado:adopts ?y }
         FILTER NOT EXISTS { ?r iado:corrects ?z } } ;
INSERT { ?r iado:effectiveUntil ?u . }
WHERE  { ?r iado:provisionOf/iado:expiryDate ?u . FILTER NOT EXISTS { ?r iado:effectiveUntil ?x } } ;

# R2 a correction applies from the start of the provision it corrects (or its own issue date if that is unknown)
INSERT { ?c iado:effectiveFrom ?e . }
WHERE  { ?c iado:corrects ?r . ?r iado:effectiveFrom ?e . FILTER NOT EXISTS { ?c iado:effectiveFrom ?x } } ;
INSERT { ?c iado:effectiveFrom ?d . }
WHERE  { ?c iado:corrects ?r ; iado:provisionOf/iado:issueDate ?d .
         FILTER NOT EXISTS { ?r iado:effectiveFrom ?e } FILTER NOT EXISTS { ?c iado:effectiveFrom ?x } } ;

# R3 an adopting provision takes the start date, the item and a copy of each value of the provision it adopts.
# Its document's issue date still records when the adopting body's group was told. The copies keep the
# amount, unit, text and condition of each value but not its group: the adopting provision's group applies.
INSERT { ?a iado:effectiveFrom ?e . }
WHERE  { ?a iado:adopts ?r . ?r iado:effectiveFrom ?e . FILTER NOT EXISTS { ?a iado:effectiveFrom ?x } } ;
INSERT { ?a iado:regulates ?i . }
WHERE  { ?a iado:adopts ?r . ?r iado:regulates ?i . FILTER NOT EXISTS { ?a iado:regulates ?x } } ;
INSERT { ?a iado:hasValue ?nv . ?nv a iado:Value ; ?p ?o . }
WHERE  { ?a iado:adopts ?r . ?r iado:hasValue ?v . ?v ?p ?o .
         FILTER (?p IN (iado:amount, iado:hasUnit, iado:textValue, iado:paidPer, iado:percentOf, iado:hasCondition, dct:spatial))
         FILTER NOT EXISTS { ?a iado:hasValue ?own . FILTER (!STRSTARTS(STR(?own), CONCAT(STR(?a), "-adopted-"))) }
         BIND (IRI(CONCAT(STR(?a), "-adopted-", MD5(STR(?v)))) AS ?nv) } ;

# R4 a blanket clause replaces every earlier provision of the same body about that kind of thing.
# Only provision-level links: the earlier document is superseded only if all its provisions are replaced (R4b).
INSERT { ?b iado:replaces ?old . }
WHERE  { ?b iado:supersedesAllEarlierOn ?kind ; iado:provisionOf ?n . ?n iado:issuedBy ?body ; iado:issueDate ?d .
         ?old iado:topicClass ?c ; iado:provisionOf ?m . ?c rdfs:subClassOf* ?kind .
         ?m iado:issuedBy ?body ; iado:issueDate ?dm .
         FILTER (?m != ?n && ?dm < ?d) } ;

# R4b a document supersedes an earlier document when its provisions replace or withdraw every provision of that document
INSERT { ?n iado:supersedes ?m . }
WHERE  { ?n iado:hasProvision ?b . ?b iado:replaces|iado:withdraws ?x . ?x iado:provisionOf ?m .
         FILTER (?m != ?n)
         FILTER NOT EXISTS { ?m iado:hasProvision ?r .
                             FILTER NOT EXISTS { ?n iado:hasProvision ?b2 . ?b2 iado:replaces|iado:withdraws ?r } } } ;

# R5 implicit revision, value by value. Two values match when they have the same scope:
#   - the same unit, the same base (percentOf) and the same period (paidPer);
#   - the same SET of items set by their provisions, of groups (value-level hasTargetGroup/applicableTo when
#     present, otherwise provision-level applicableTo), of places (value-level dct:spatial when present,
#     otherwise provision-level dct:spatial), and of conditions (the union of value- and provision-level
#     hasCondition links). Value-level group/place scope replaces the provision default for that value; it
#     does not intersect with or narrow that default. Conditions, unlike group/place defaults, are additive.
# Sets are compared for equality, not overlap: a later rate for staff does not revise a rate that was for staff
# and pensioners together, and a broader group does not revise a narrower one (no subsumption between groups).
# A condition is compared by type and value when both are given, else by its printed words (case and spacing
# ignored). A condition of type NoRestriction ("all cities irrespective of class") is an explicit scope marker,
# distinct from silence. The issuers and the exclusions (exceptFor) must also agree. Stubs take no part.
# A value under a condition of type UnknownCondition, or with no group at all, takes no part in R5: what it
# applies to is not known well enough to say what it revises.
# Order: valid time first (the effective date of the provision), knowledge time second (the issue date of its
# document). So a document issued later but effective earlier sits earlier in the chain.
# R5a a value revises the nearest earlier value with the same scope, in another provision that does not already
# replace, correct or adopt the earlier one.
# R5b two values with the same scope, the same effective date and the same issue date but a different amount or
# wording conflict (iado:conflictsWith); neither revises the other, and shape S20 reports them.
# R5c a provision implicitly replaces an earlier provision only when the earlier provision is explicitly
# marked iado:allValuesRecorded true AND every recorded value is revised. Missing/false completeness means
# completeness is unknown/not established: retain value-level revisions and infer modifies, never
# implicitlyReplaces. This guards against treating a partial transcription of a schedule as a full replacement.
INSERT { ?v tmp:base ?b ; tmp:e ?e ; tmp:k ?k . }
WHERE  { ?r iado:hasValue ?v ; iado:effectiveFrom ?e ; iado:provisionOf/iado:issueDate ?k .
         FILTER NOT EXISTS { ?r iado:knownOnlyByCitation true }
         FILTER NOT EXISTS { ?r iado:provisionOf/iado:knownOnlyByCitation true }
         FILTER EXISTS { ?r iado:regulates ?any ; iado:provisionOf/iado:issuedBy ?issuer }
         OPTIONAL { ?v iado:hasUnit ?u } OPTIONAL { ?v iado:percentOf ?pb } OPTIONAL { ?v iado:paidPer ?pp }
         BIND (CONCAT(STR(COALESCE(?u, "")), "|", STR(COALESCE(?pb, "")), "|",
                      LCASE(STR(COALESCE(?pp, "")))) AS ?b) } ;
INSERT { ?v tmp:f ?f . }
WHERE  { ?v tmp:base ?b . ?r iado:hasValue ?v ; iado:regulates ?i . BIND (CONCAT("item|", STR(?i)) AS ?f) } ;
INSERT { ?v tmp:f ?f . }
WHERE  { ?v tmp:base ?b . ?r iado:hasValue ?v ; iado:provisionOf/iado:issuedBy ?issuer .
         BIND (CONCAT("issuer|", STR(?issuer)) AS ?f) } ;
INSERT { ?v tmp:f ?f . }
WHERE  { ?v tmp:base ?b . ?r iado:hasValue ?v ; iado:exceptFor ?excluded .
         BIND (CONCAT("except|", STR(?excluded)) AS ?f) } ;
INSERT { ?v tmp:f ?f . }
WHERE  { ?v tmp:base ?b .
         { ?v iado:hasTargetGroup|iado:applicableTo ?g }
         UNION { ?r iado:hasValue ?v ; iado:applicableTo ?g . FILTER NOT EXISTS { ?v iado:hasTargetGroup|iado:applicableTo ?x } }
         BIND (CONCAT("group|", STR(?g)) AS ?f) } ;
INSERT { ?v tmp:f ?f . }
WHERE  { ?v tmp:base ?b .
         { ?v dct:spatial ?pl } UNION { ?r iado:hasValue ?v ; dct:spatial ?pl . FILTER NOT EXISTS { ?v dct:spatial ?x } }
         BIND (CONCAT("place|", STR(?pl)) AS ?f) } ;
INSERT { ?v tmp:f ?f . }
WHERE  { ?v tmp:base ?b .
         { ?v iado:hasCondition ?c } UNION { ?r iado:hasValue ?v ; iado:hasCondition ?c }
         OPTIONAL { ?c iado:hasConditionType ?ct } OPTIONAL { ?c iado:conditionValue ?cv } OPTIONAL { ?c iado:conditionText ?cx }
         FILTER (!BOUND(?ct) || ?ct != iado:UnknownCondition)
         BIND (IF(BOUND(?ct) && ?ct = iado:NoRestriction, "scope|explicit-unrestricted",
               IF(BOUND(?ct) && BOUND(?cv), CONCAT("cond|", STR(?ct), "=", LCASE(STR(?cv))),
                  CONCAT("cond|", LCASE(REPLACE(STR(COALESCE(?cx, ?c)), "\\s+", " "))))) AS ?f) } ;
INSERT { ?v tmp:skip true . }
WHERE  { ?v tmp:base ?b .
         { { ?v iado:hasCondition ?c } UNION { ?r iado:hasValue ?v ; iado:hasCondition ?c } ?c iado:hasConditionType iado:UnknownCondition }
         UNION { ?v tmp:base ?gb . FILTER NOT EXISTS { ?v tmp:f ?gf . FILTER (STRSTARTS(?gf, "group|")) } } } ;
INSERT { ?v2 tmp:same ?v1 . }
WHERE  { ?v1 tmp:base ?b . ?v2 tmp:base ?b . FILTER (?v1 != ?v2)
         FILTER NOT EXISTS { ?v1 tmp:skip true } FILTER NOT EXISTS { ?v2 tmp:skip true }
         FILTER NOT EXISTS { ?v1 tmp:f ?f1 . FILTER NOT EXISTS { ?v2 tmp:f ?f1 } }
         FILTER NOT EXISTS { ?v2 tmp:f ?f2 . FILTER NOT EXISTS { ?v1 tmp:f ?f2 } } } ;
INSERT { ?v2 iado:revisesValue ?v1 . }
WHERE  { ?v2 tmp:same ?v1 ; tmp:e ?e2 ; tmp:k ?k2 . ?v1 tmp:e ?e1 ; tmp:k ?k1 .
         FILTER (?e2 > ?e1 || (?e2 = ?e1 && ?k2 > ?k1))
         ?new iado:hasValue ?v2 . ?old iado:hasValue ?v1 . FILTER (?new != ?old)
         FILTER NOT EXISTS { ?new iado:replaces|iado:corrects|iado:adopts ?old }
         FILTER NOT EXISTS { ?v2 tmp:same ?vm . ?vm tmp:same ?v1 ; tmp:e ?em ; tmp:k ?km .
                             FILTER ((?em > ?e1 || (?em = ?e1 && ?km > ?k1)) && (?em < ?e2 || (?em = ?e2 && ?km < ?k2))) } } ;
INSERT { ?v1 iado:conflictsWith ?v2 . }
WHERE  { ?v2 tmp:same ?v1 ; tmp:e ?e ; tmp:k ?k . ?v1 tmp:e ?e ; tmp:k ?k .
         OPTIONAL { ?v1 iado:amount ?a1 } OPTIONAL { ?v2 iado:amount ?a2 }
         OPTIONAL { ?v1 iado:textValue ?t1 } OPTIONAL { ?v2 iado:textValue ?t2 }
         FILTER (BOUND(?a1) != BOUND(?a2) || (BOUND(?a1) && ?a1 != ?a2)
                 || COALESCE(LCASE(STR(?t1)), "") != COALESCE(LCASE(STR(?t2)), "")) } ;
DELETE WHERE { ?v tmp:base ?b . } ;
DELETE WHERE { ?v tmp:e ?e . } ;
DELETE WHERE { ?v tmp:k ?k . } ;
DELETE WHERE { ?v tmp:f ?f . } ;
DELETE WHERE { ?v tmp:skip ?s . } ;
DELETE WHERE { ?v tmp:same ?w . } ;
INSERT { ?new iado:implicitlyReplaces ?old . }
WHERE  { ?new iado:hasValue/iado:revisesValue/^iado:hasValue ?old . FILTER (?new != ?old)
         FILTER NOT EXISTS { ?old (iado:provisionOf)?/iado:knownOnlyByCitation true }
         FILTER NOT EXISTS { ?new (iado:provisionOf)?/iado:knownOnlyByCitation true }
         FILTER EXISTS { ?old iado:allValuesRecorded true }
         FILTER NOT EXISTS { ?old iado:hasValue ?v1 . FILTER NOT EXISTS { ?new iado:hasValue/iado:revisesValue ?v1 } }
         FILTER NOT EXISTS { ?new iado:replaces|iado:corrects ?old } } ;
INSERT { ?new iado:modifies ?old . }
WHERE  { ?new iado:hasValue/iado:revisesValue/^iado:hasValue ?old . FILTER (?new != ?old)
         FILTER NOT EXISTS { ?old (iado:provisionOf)?/iado:knownOnlyByCitation true }
         FILTER NOT EXISTS { ?new (iado:provisionOf)?/iado:knownOnlyByCitation true }
         FILTER NOT EXISTS { ?new iado:replaces|iado:corrects|iado:implicitlyReplaces ?old } } ;

# R6 a provision is about the class of what it sets, announces, makes, advertises, publishes or constitutes
INSERT { ?r iado:topicClass ?c . }
WHERE  { ?r iado:regulates|iado:announces|iado:makes|iado:advertises|iado:publishes|iado:constitutes ?x . ?x rdf:type ?c .
         FILTER (STRSTARTS(STR(?c), STR(iado:)) && ?c != iado:RegulatedItem) } ;

# R9 a provision that changes the words of a part or instrument amends it; changing the words of a provision
# modifies that provision
INSERT { ?r iado:amends ?t . }
WHERE  { ?r iado:hasTextAmendment/iado:amendsTextOf ?t . FILTER NOT EXISTS { ?t a iado:Provision } } ;
INSERT { ?r iado:modifies ?t . }
WHERE  { ?r iado:hasTextAmendment/iado:amendsTextOf ?t . ?t a iado:Provision . FILTER NOT EXISTS { ?r iado:replaces|iado:corrects ?t } }
