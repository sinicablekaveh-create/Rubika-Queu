# V3 queue error rotation

When a recipient fails, the row is rotated to the end of that account's persisted recipient array. Its destination, error text, server code, retry count, and last-error timestamp stay attached to the same row. The next eligible recipient is selected without pausing for that row's individual backoff.

Failures before dispatch are retriable per recipient: the row remains pending with a persisted not_before timestamp and moves to the FIFO tail. JobStore.next skips rows whose deadline has not arrived; processPending waits only when no other recipient is currently eligible.

Definitive per-recipient rejections and unresolvable recipients are marked skipped and moved to the tail for reporting. A transport failure after dispatch is marked uncertain and moved to the tail, but is never automatically retried. Authentication failures and server rate limits remain account/global pauses and are not bypassed by switching recipients. Each account continues to use its own JobStore file and service.
