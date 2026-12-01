with source as (
    select * from public.raw_events
)

select
    id,
    repo,
    language,
    stars,
    ts,
    date_trunc('minute', ts) as event_minute
from source
