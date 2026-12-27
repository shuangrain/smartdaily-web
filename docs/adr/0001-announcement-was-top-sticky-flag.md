# Record sticky `was_top` on announcements

SmartDaily's `is_top` flag reflects only an announcement's current live pin state, so subsequent syncs overwrite it when an announcement is unpinned before being recalled. We added a separate sticky `was_top` column on `announcements` updated via `old_was_top OR incoming_was_top OR current_is_top` so the historical fact ("has ever been pinned") survives unpinning and recall, while list ordering continues to pin only active items (`is_top AND NOT is_deleted`).

## Considered Options

- **Reuse `is_top` alone for recalled badges**: Rejected because `is_top` is synced from upstream current state. Any announcement that transitions `pinned -> unpinned -> recalled` loses `is_top` on the unpin sync, making it impossible to distinguish from a never-pinned announcement once recalled.
- **Set `was_top` only at recall time**: Rejected in favor of updating `was_top` eagerly via sticky OR with `current_is_top`. A live pinned announcement trivially satisfies "has ever been pinned," so recording it on every sync avoids special-casing recall transitions and keeps the write path monotonic.

## Consequences

- Live pinned announcements store `was_top = 1` alongside `is_top = 1`, and the announcement detail payload exposes `was_top` unconditionally; the frontend is responsible for showing the "曾被置頂" badge only when `is_deleted` is true (and the active pin badge when live and `is_top` is true).
- **Migration `0004` backfill limit**: `UPDATE announcements SET was_top = 1 WHERE is_top = 1` can only backfill rows whose last stored state was pinned. Announcements that were pinned, unpinned, and recalled before `0004` ran have no prior pin history in SQLite and cannot be retroactively marked; this is an accepted, unavoidable limitation.
