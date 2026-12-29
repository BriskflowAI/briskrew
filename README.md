# briskrew

Standalone Frappe v16 (`>=16.60.0,<17.0.0`, pinned to `v16.68.0`) app delivering the **briskrew** Cobalt & Lime HR, Stock, and Assets experience on top of stock `frappe/erpnext` and `frappe/hrms` using Frappe Desk **Vue Islands** (`type: "Frappe UI"` Desk `Page` records).

## Architecture

Instead of forking `frappe/hrms` and shipping a separate SPA shell under `/flow`, `briskrew` installs cleanly alongside stock `erpnext` and `hrms`:

1. **Layer 1 — Pure CSS Theme** (`briskrew/public/css/`):
   - `briskrew-tokens.css` defines the Cobalt & Lime design tokens (`#F2F4F9` paper, `#0E1433` ink, `#2B3FE0` cobalt accent, `#C9F24B` lime highlight, Geist font stack).
   - `briskrew-desk.css` maps those tokens onto Frappe v16.68.0 Espresso CSS variables (light-mode scoped to `:root, [data-theme="light"]` so dark mode remains legible) with additive polish for Desk surfaces—zero JavaScript overrides.
   - `website.css` styles Frappe's login and password-update pages using `/assets/briskrew/images/mark.svg`.
2. **Layer 2 — Desk Vue Islands** (`briskrew/briskrew/page/` + `frontend/`):
   - 12 standard Desk `Page` fixtures (`type: "Frappe UI"`, `module: "Briskrew"`, `island: "briskrew.<id>"`) mounted directly inside the Frappe Desk chrome:
     - `briskrew-home`, `briskrew-inbox`, `briskrew-my-leave`, `briskrew-apply-leave`, `briskrew-attendance`, `briskrew-people`, `briskrew-leave-policies`, `briskrew-payroll-review`, `briskrew-stock-levels`, `briskrew-item-profile`, `briskrew-asset-register`, `briskrew-asset-profile`.
3. **Layer 3 — Whitelisted APIs, Branding & Approver Hooks** (`briskrew/api/` & `briskrew/hooks.py`):
   - `briskrew.install.after_install` and patch `briskrew.patches.v1_0.apply_briskrew_branding` run `briskrew.api.branding.apply()` to update default site branding and default Salary Slip print format (`Salary Slip briskrew`).
   - `doc_events` wire `Employee.before_save` (`set_default_approvers`) and `before_validate` (`set_request_approver`) on `Leave Application`, `Expense Claim`, and `Shift Request`.
4. **Legacy `/flow` Redirects** (`briskrew/www/flow_redirect.py`):
   - Maps legacy `/flow` and `/flow/<path>` URLs (preserving query strings) to their corresponding `/app/briskrew-*`, `/app/<doctype-slug>`, or `/app/query-report/<report>` Desk routes.
5. **Prints & Email Footer**:
   - `briskrew` Print Style (`briskrew/briskrew/print_style/briskrew/`)
   - `Salary Slip briskrew` Print Format (`briskrew/briskrew/print_format/salary_slip_briskrew/`)
   - Single-line email footer (`briskrew/templates/emails/email_footer.html`) with `default_mail_footer = "Sent from briskrew"`.

## Setup

Pinned versions live in `deploy/build.env` and `deploy/apps.json`:

- `frappe`: `v16.68.0`
- `erpnext`: `v16.64.1`
- `hrms`: `v16.62.0`
- `crm`: `v1.86.0`
- `briskrew`: `main`

### Local Bench

```bash
bench init --frappe-branch v16.68.0 frappe-bench
cd frappe-bench
bench get-app --branch v16.64.1 erpnext https://github.com/frappe/erpnext
bench get-app --branch v16.62.0 hrms https://github.com/frappe/hrms
bench get-app briskrew https://github.com/BriskflowAI/briskrew
bench --site <site> install-app erpnext hrms briskrew
bench --site <site> migrate
```

### Frontend / Islands Build

Build the Vue Islands bundle from `frontend/` and collect assets in Frappe:

```bash
cd frontend
npm install
npm run build
cd ..
bench build --app briskrew
```

## Migration from `brisk-hrms`

1. Replace the forked `BriskflowAI/brisk-hrms` entry in your deployment's `apps.json` with stock `frappe/hrms` (`v16.62.0`) plus `BriskflowAI/briskrew` (see `deploy/apps.json` and `deploy/build.env`).
2. Run `bench --site <site> install-app briskrew` (if not yet installed) and `bench --site <site> migrate`.
3. Existing bookmarks and links under `/flow/*` automatically redirect to `/app/briskrew-*` (with query strings preserved).
4. Re-save or verify any custom `Website Settings` / `System Settings` logo paths pointing to `/assets/hrms/briskrew/*` so they reference `/assets/briskrew/images/*`.

## License

GNU General Public License v3.0 or later — see [license.txt](license.txt).
