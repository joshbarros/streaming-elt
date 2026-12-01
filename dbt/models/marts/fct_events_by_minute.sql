select
    event_minute,
    count(*) as events,
    sum(stars) as stars,
    count(distinct repo) as repos
from {{ ref('stg_events') }}
group by event_minute
order by event_minute desc
