-- All evidence for one parent, grouped by source. Header readings are provisional.
SELECT d.filename,m.pg,m.ln,m.stage,m.label,m.assertion,m.excerpt
FROM documents d JOIN mentions m USING(doc)
WHERE EXISTS (SELECT 1 FROM mentions i WHERE i.doc=d.doc AND i.code='ID_PART' AND i.label='A-501')
ORDER BY d.filename,m.pg,m.ln;
-- Check wording and provenance at both ends.
SELECT * FROM evidence;
-- Count verified visits, never count a proposal as a second installation.
SELECT parent, material, COUNT(DISTINCT visit) AS visits FROM performed_material GROUP BY parent,material;
SELECT parent,first_code,relation,second_code,COUNT(DISTINCT visit) AS visits FROM verified GROUP BY parent,first_code,relation,second_code;
