CREATE TABLE calls(bank TEXT, service TEXT, minute INTEGER, code INTEGER, ms INTEGER);

CREATE VIEW summary AS
WITH RECURSIVE clock(m) AS (
  VALUES(0) UNION ALL SELECT m+1 FROM clock WHERE m<59
), ranked AS (
  SELECT *, row_number() OVER (PARTITION BY bank,service ORDER BY ms) AS pos,
         count(*) OVER (PARTITION BY bank,service) AS n FROM calls
), totals AS (
  SELECT bank, service, count(*) AS requests, sum(code>=400) AS failures,
         min(CASE WHEN pos*100>=95*n THEN ms END) AS p95
  FROM ranked GROUP BY bank,service
), minutes AS (
  SELECT t.bank,t.service,m,
    CASE WHEN count(c.code)=0 THEN 'gap'
         WHEN avg(c.code>=400)>=0.1 THEN 'error'
         WHEN avg(c.ms)>800 THEN 'slow'
         ELSE 'ok' END AS state
  FROM totals t CROSS JOIN clock
  LEFT JOIN calls c ON c.bank=t.bank AND c.service=t.service AND c.minute=m
  GROUP BY t.bank,t.service,m
), errors AS (
  SELECT bank,service,code,count(*) AS hits FROM calls
  WHERE code>=400 GROUP BY bank,service,code
)
SELECT t.*,
 (SELECT group_concat('HTTP '||code||' x '||hits, ', ') FROM errors e
  WHERE e.bank=t.bank AND e.service=t.service),
 (SELECT group_concat(state,',') FROM
   (SELECT state FROM minutes a WHERE a.bank=t.bank AND a.service=t.service ORDER BY m))
FROM totals t;
