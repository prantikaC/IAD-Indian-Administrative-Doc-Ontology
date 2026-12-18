# IADO derivation rules, part 2: end dates and document status. Run once, after iado-rules.ru.
# Both are as known from the documents in the graph on the run date (iado:statusDate): a document that is not in the
# graph can end a provision the graph still shows as applying. docs/status.md gives the full truth table.
# The run date is given by the triple <urn:iado:tmp:run> <urn:iado:tmp:date> "YYYY-MM-DD"^^xsd:date when the
# caller adds it (scripts/derive_snapshot.py --date); without it the rules use today's date.
# The part can be rerun on a graph it has already run on: it first removes the end dates and statuses it
# derived before (statuses carry iado:statusDerived true), and keeps a status stated in the data.
PREFIX iado: <https://w3id.org/iado#>
PREFIX dct:  <http://purl.org/dc/terms/>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
PREFIX tmp:  <urn:iado:tmp:>

DELETE { ?n iado:hasStatus ?s ; iado:statusDate ?d ; iado:statusDerived true . }
WHERE  { ?n iado:statusDerived true ; iado:hasStatus ?s ; iado:statusDate ?d } ;
DELETE WHERE { ?r iado:endedOn ?d . } ;

# R7 end dates. iado:effectiveUntil is the end the sources set: printed on the provision, or moved by an
# extension to the extending provision's end. iado:endedOn is when the provision in fact stops applying: the
# earlier of its effectiveUntil and the start of the first provision that replaces, implicitly replaces,
# corrects or withdraws it. A savings clause (keepsApplicable) keeps it applying after such a change, so only
# its own end counts. A modification or a suspension does not end a provision.
# Extensions chain: when C extends B and B extends A, C's end is also A's end, so the latest end along the chain
# is taken.
DELETE { ?old iado:effectiveUntil ?u1 . }
INSERT { ?old iado:effectiveUntil ?u2 . }
WHERE  { { SELECT ?old (MAX(?u) AS ?u2) WHERE { ?x iado:extends+ ?old ; iado:effectiveUntil ?u } GROUP BY ?old }
         ?old iado:effectiveUntil ?u1 . FILTER (?u2 > ?u1) } ;
INSERT { ?r tmp:chg ?c . }
WHERE  { SELECT ?r (MIN(?e) AS ?c) WHERE {
           ?new iado:replaces|iado:implicitlyReplaces|iado:corrects|iado:withdraws ?r ; iado:effectiveFrom ?e .
           FILTER NOT EXISTS { ?s iado:keepsApplicable ?r } } GROUP BY ?r } ;
INSERT { ?r iado:endedOn ?d . ?r tmp:byChange ?bc . }
WHERE  { ?n iado:hasProvision ?r .
         OPTIONAL { ?r iado:effectiveUntil ?u }
         OPTIONAL { ?r tmp:chg ?c }
         FILTER (BOUND(?u) || BOUND(?c))
         FILTER NOT EXISTS { ?r iado:endedOn ?x }
         BIND (BOUND(?c) && (!BOUND(?u) || ?c <= ?u) AS ?bc)
         BIND (IF(?bc, ?c, ?u) AS ?d) } ;

# R8 status of a document on the run date D. Each provision is first put in one state on D:
#   P not yet applying (effectiveFrom after D)
#   A applying
#   S ended by a later provision (endedOn on or before D, and the change came first)
#   L lapsed (endedOn on or before D, and its own end came first)
#   K kept by a savings clause although a later provision that took effect on or before D replaced, corrected
#     or withdrew it; it counts as both applying and superseded
# The document then takes the status of the first row that fits:
#   Undetermined      the document is a stub (iado:knownOnlyByCitation true), which records only the provisions later
#                     documents cite, or some provision has no start date after the date rules
#   NotYetInForce     every provision is P
#   InForce           some provision is A or P, none is S or K (some may be L)
#   PartlySuperseded  some provision is A, P or K, and some is S or K
#   FullySuperseded   every provision is S
#   Lapsed            every provision is L
#   Ended             no provision is A, P or K; some are S and the rest L
# FullySuperseded, Lapsed and Ended claim that no provision applies any more. They are given only to a document marked
# iado:allProvisionsRecorded true; otherwise a provision that was not entered may still apply, and the status is Undetermined.
INSERT { ?r tmp:st ?st . }
WHERE  { ?n iado:hasProvision ?r .
         OPTIONAL { tmp:run tmp:date ?given }
         BIND (COALESCE(?given, STRDT(SUBSTR(STR(NOW()), 1, 10), xsd:date)) AS ?t)
         OPTIONAL { ?r iado:effectiveFrom ?f } OPTIONAL { ?r iado:endedOn ?d } OPTIONAL { ?r tmp:byChange ?bc }
         BIND (IF(BOUND(?d) && ?d <= ?t, IF(?bc, "S", "L"),
               IF(EXISTS { ?s iado:keepsApplicable ?r .
                           ?x iado:replaces|iado:implicitlyReplaces|iado:corrects|iado:withdraws ?r ; iado:effectiveFrom ?xe .
                           FILTER (?xe <= ?t) }, "K",
               IF(BOUND(?f) && ?f > ?t, "P", "A"))) AS ?st) } ;
INSERT { ?n iado:hasStatus ?status ; iado:statusDerived true . }
WHERE  { ?n iado:hasProvision ?any .
         FILTER NOT EXISTS { ?n iado:hasStatus ?old }
         BIND (EXISTS { ?n iado:hasProvision/tmp:st "P" } AS ?p)
         BIND (EXISTS { ?n iado:hasProvision/tmp:st "A" } AS ?a)
         BIND (EXISTS { ?n iado:hasProvision/tmp:st "S" } AS ?s)
         BIND (EXISTS { ?n iado:hasProvision/tmp:st "L" } AS ?l)
         BIND (EXISTS { ?n iado:hasProvision/tmp:st "K" } AS ?k)
         BIND (EXISTS { ?n iado:knownOnlyByCitation true }
               || EXISTS { ?n iado:hasProvision ?u . FILTER NOT EXISTS { ?u iado:effectiveFrom ?uf } } AS ?unknown)
         BIND (EXISTS { ?n iado:allProvisionsRecorded true } AS ?complete)
         BIND (IF(?unknown, iado:Undetermined,
               IF(?p && !?a && !?s && !?l && !?k, iado:NotYetInForce,
               IF((?a || ?p) && !?s && !?k, iado:InForce,
               IF(?a || ?p || ?k, iado:PartlySuperseded,
               IF(!?complete, iado:Undetermined,
               IF(?s && !?l, iado:FullySuperseded,
               IF(?l && !?s, iado:Lapsed, iado:Ended))))))) AS ?status) } ;
INSERT { ?n iado:statusDate ?today . }
WHERE  { ?n iado:statusDerived true . FILTER NOT EXISTS { ?n iado:statusDate ?x }
         OPTIONAL { tmp:run tmp:date ?given }
         BIND (COALESCE(?given, STRDT(SUBSTR(STR(NOW()), 1, 10), xsd:date)) AS ?today) } ;
DELETE WHERE { ?r tmp:st ?s . } ;
DELETE WHERE { ?r tmp:byChange ?b . } ;
DELETE WHERE { ?r tmp:chg ?c . }
