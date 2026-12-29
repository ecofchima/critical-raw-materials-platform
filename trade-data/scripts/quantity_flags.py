"""Flag quantities that look wrong. Used for both versions of the dataset.

How a price is judged. The usual price of a code in a year is the price in the middle of
the trade by value (value-weighted median), so many tiny shipments do not move it. A price
over 20 times above or below it is unusual. It is then compared with other years:
- "unusual price, seen in other years": within 5 times of what the same exporter, or the same
  importer, usually pays relative to the usual price. Often real, such as low-grade ore.
- "likely error": far from both, or from the only one with at least 3 other years to compare.
- "unusual price, small shipment": far above the usual price but under 100,000 dollars, such as samples.
- "unusual price, cannot be checked": too few other years.
"""


def flag_quantities(con, path):
    """Read table f (year, i, j, hs, v in thousand USD, q in tonnes) and write the flags to a parquet file."""
    con.execute("""create table p as select *, v * 1000 / q as price, sum(q) over (partition by hs, year) tq from f where q > 0""")
    con.execute("""create table u as select p.*, ref, ln(price / ref) as r from p join (select hs, year, min(price) ref from
        (select hs, year, price, sum(v) over (partition by hs, year order by price) c, sum(v) over (partition by hs, year) t from p) where c >= t / 2 group by 1, 2) using (hs, year)""")
    for side in 'ij':  # relative price of each exporter (i) and importer (j) by code and year, value-weighted
        con.execute(f"create table h{side} as select {side} as k, hs, year, sum(r * v) / sum(v) as r from u group by 1, 2, 3")
    con.execute("create table odd as select * from u where abs(r) > ln(20)")
    for side in 'ij':
        con.execute(f"""create table o{side} as select o.year, o.i, o.j, o.hs, median(h.r) m, count(*) n from odd o join h{side} h on h.k = o.{side} and h.hs = o.hs and h.year <> o.year group by all""")
    con.execute(f"""copy (select year, i, j, hs, case when abs(r - a.m) <= ln(5) and a.n >= 3 or abs(r - b.m) <= ln(5) and b.n >= 3 then 'unusual price, seen in other years'
            when r > 0 and v < 100 then 'unusual price, small shipment'
            when a.n >= 3 or b.n >= 3 then 'likely error' else 'unusual price, cannot be checked' end as flag,
            round(price, 2) as price, round(ref, 2) as usual_price, round(exp(r), 6) as ratio, q / tq as share_t
        from odd left join oi a using (year, i, j, hs) left join oj b using (year, i, j, hs)
        union all select year, i, j, hs, 'missing', null, null, null, null from f where q is null) to '{path}' (format parquet)""")
