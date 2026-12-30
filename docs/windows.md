# Filters and window functions

An aggregate with `FILTER (WHERE condition)` reads only rows for which the condition is true. A window function adds a result to each row after grouping and HAVING, before DISTINCT, outer sorting and LIMIT.

```sql
CREATE TABLE sales(id INTEGER PRIMARY KEY, team TEXT, score INT);
INSERT INTO sales VALUES (1,'north',5),(2,'south',4),(3,'north',7),(4,'north',7);

SELECT id, team, score,
       rank() OVER (PARTITION BY team ORDER BY score DESC) AS place,
       lag(score) OVER by_time AS previous,
       sum(score) FILTER (WHERE score >= 5) OVER by_time AS running
FROM sales
WINDOW by_time AS (PARTITION BY team ORDER BY id ROWS UNBOUNDED PRECEDING)
ORDER BY id;
```

| id | team | score | place | previous | running |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | north | 5 | 3 | NULL | 5 |
| 2 | south | 4 | 1 | NULL | NULL |
| 3 | north | 7 | 1 | 5 | 12 |
| 4 | north | 7 | 1 | 7 | 19 |

## Supported forms

- Rank rows with `row_number()`, `rank()`, `dense_rank()`, `percent_rank()`, `cume_dist()` or `ntile(n)`.
- Look across a partition with `lag(expr [, offset [, default]])` or `lead(expr [, offset [, default]])`. These functions ignore frame boundaries.
- Read positions in the frame with `first_value(expr)`, `last_value(expr)` or `nth_value(expr, n)`. Positions start at 1.
- Use any supported aggregate with `OVER`. A filter belongs before OVER and applies only to an aggregate. DISTINCT is supported on ordinary single-argument aggregates only.
- Use `OVER (...)`, `OVER ()` or `OVER name`. A named window is defined after HAVING and before the outer ORDER BY. Include an outer ORDER BY to guarantee result order. Use a unique tie breaker in the window order when row positions must be deterministic.

An ordered window defaults to `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. All rows equal on the window ordering terms are peers and share the same frame end. With no ordering, all rows in the partition are peers. `ROWS` uses individual row positions. It accepts non-negative integer literal offsets, CURRENT ROW and unbounded endpoints, including `ROWS BETWEEN 2 PRECEDING AND 1 FOLLOWING`. RANGE supports an unbounded start with CURRENT ROW or UNBOUNDED FOLLOWING as its end. GROUPS, EXCLUDE, window chaining and numeric RANGE offsets are outside this subset.

Blood discards unused named windows before binding their expressions and subqueries. SQLite can still report a missing table inside an unused window subquery.

## Execution costs and tests

The general [window evaluator](../engine/window.blood) materializes input rows in memory. It reuses a sort for adjacent calls over the same named window. Moving sums, averages and counts maintain the current aggregate as rows enter and leave. A monotone queue tracks candidates for moving minima and maxima. Moving string concatenation still rebuilds the text when the start of a frame changes. Producing a long concatenated string per row can take quadratic time and space.

When a query only needs the first few rows in each partition, a [bounded scan](../engine/window_top.blood) can avoid sorting the entire input. For example, this query selects the two highest scores per team and breaks ties by id.

```sql
WITH ranked AS (
    SELECT id, team, score,
           row_number() OVER (PARTITION BY team ORDER BY score DESC, id) AS place
    FROM sales
)
SELECT team, id, score FROM ranked WHERE place <= 2 ORDER BY team, place;
```

The scan keeps at most the requested number of row positions per partition, preserves input order for ties and copies projected values only for the winners. It accepts a leading comparison with a positive integer literal or bound parameter up to 128. The outer query still applies its original filter, grouping and ordering. A single CTE or derived table is eligible when it reads one source in table order, projects only columns and one `row_number()`, and partitions and orders by columns. Queries with an inner LIMIT, secondary index scan, extra windows or computed projections use the general evaluator. [Regression tests](../engine/window_top_tests.blood) cover ties, NULLs, mixed types, parameters and expression errors.

[Window tests](../tests/window_sql.py) compare 3,696 combinations with [native SQLite](https://sqlite.org/windowfunctions.html) on a nine-row dataset. Some CLI versions print floating-point results at different precision. The matrix accepts a relative difference up to `6e-15` for real-valued percent ranks, cumulative distributions and averages. The other cases use exact text comparisons.

## A difference in SQLite 3.55.0

In the test matrix, 11 of the 3,696 queries produced different output on the upstream SQLite 3.55.0 build. The 21 differing rows all involve a filtered sum over a frame that begins two positions ahead. The suite checks each of those rows against an equivalent CASE expression on both engines. It reports a warning when it encounters this specific difference. The timed benchmarks use other queries.

Run these two statements separately on the same connection.

```sql
CREATE TABLE t(id INTEGER PRIMARY KEY, x INTEGER);
INSERT INTO t VALUES (1,3),(2,1),(3,1),(4,2),(5,4),(6,NULL),(7,-4),(8,NULL),(9,2);

SELECT id, sum(x) FILTER (WHERE id%2=1) OVER
  (ORDER BY id ROWS BETWEEN 2 FOLLOWING AND UNBOUNDED FOLLOWING)
FROM t ORDER BY id;

SELECT id, sum(CASE WHEN id%2=1 THEN x END) OVER
  (ORDER BY id ROWS BETWEEN 2 FOLLOWING AND UNBOUNDED FOLLOWING)
FROM t ORDER BY id;
```

For id 1 the frame starts at id 3. The four odd rows contribute 1, 4, −4 and 2, for a sum of 3. Blood and the tested SQLite 3.45.1, 3.51.0 and 3.53.4 builds return 3 with both expressions. The tested [upstream SQLite 3.55.0](https://sqlite.org/releaselog/3_55_0.html) returns 2 for FILTER and 3 for CASE. Results can also change when combining multiple window expressions into one query. This observation is specific to the builds and statements tested.
