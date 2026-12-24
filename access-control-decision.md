# Access Control Decision Note (Task 1)

- **Decision:** Use centralized route decorators (`@login_required`, `@roles_required(...)`) backed by session-stored `role` and `branch_id` for coarse authorization, paired with explicit ownership/branch checks inside object-level handlers.
- **Alternative Considered:** Relying solely on ad-hoc `if session["role"] == ...` checks inside every route handler.
- **Trade-Off Accepted:** Centralized decorators prevent accidental omission of role gates on new staff pages, while keeping object-level checks (`order.customer_id` / `order.branch_id`) in handlers adds slight code duplication and requires disciplined review so IDOR bugs do not slip through.