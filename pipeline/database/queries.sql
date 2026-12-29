SELECT parent_pn, COUNT(DISTINCT visit) AS visits FROM usable GROUP BY parent_pn;
SELECT stage,subject,detail,status,url,locator FROM usable WHERE parent_pn='740120C' ORDER BY id;
SELECT * FROM action_history;
SELECT * FROM material_history;
SELECT parent_pn,subject,COUNT(DISTINCT visit) FROM usable WHERE kind='material' GROUP BY parent_pn,subject;
SELECT parent_pn,detail,url,locator FROM trace WHERE visit_review='hold' AND kind='identity';
