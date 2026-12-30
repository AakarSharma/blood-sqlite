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

## Execution costs and tests

The [window evaluator](../engine/window.blood) materializes input rows in memory. It reuses a sort for adjacent calls over the same named window. Running aggregates extend a shared accumulator while the start of the frame stays fixed. Moving the start recomputes that frame, so very wide moving windows can take quadratic time. Consider using a running aggregate if it answers the intended question.

[Window tests](../tests/window_sql.py) compare 3,696 combinations with [native SQLite](https://sqlite.org/windowfunctions.html) on a nine-row dataset. Some CLI versions print floating-point results at different precision. The matrix accepts a relative difference up to `6e-15` for real-valued percent ranks, cumulative distributions and averages. The other cases use exact text comparisons.
