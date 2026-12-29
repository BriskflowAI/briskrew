from urllib.parse import quote, unquote

import frappe

no_cache = 1

EXACT_ROUTES = {
	"": "/app/briskrew-home",
	"inbox": "/app/briskrew-inbox",
	"leave": "/app/briskrew-my-leave",
	"leave/apply": "/app/briskrew-apply-leave",
	"attendance": "/app/briskrew-attendance",
	"people": "/app/briskrew-people",
	"leave-policies": "/app/briskrew-leave-policies",
	"payroll-review": "/app/briskrew-payroll-review",
	"stock-levels": "/app/briskrew-stock-levels",
	"asset-register": "/app/briskrew-asset-register",
	"org-chart": "/app/organizational-chart",
	"team-updates": "/app/team-updates",
}

PREFIX_ROUTES = (
	("payroll-review/", "/app/briskrew-payroll-review/"),
	("payroll/", "/app/briskrew-payroll-review/"),
	("item/", "/app/briskrew-item-profile/"),
	("asset/", "/app/briskrew-asset-profile/"),
)


def _doctype_to_slug(doctype: str) -> str:
	"""Convert a DocType name (e.g. 'Leave Application') into its Desk URL slug."""
	return frappe.scrub(unquote(doctype).strip()).replace("_", "-")


def resolve_flow_target(path: str) -> str:
	"""Map a legacy /flow path onto its Desk /app/* target."""
	raw = (path or "").strip()
	if raw == "/flow" or raw == "/flow/":
		return "/app/briskrew-home"
	if raw.startswith("/flow/"):
		subpath = raw[len("/flow/") :].strip("/")
	else:
		subpath = raw.strip("/")

	if subpath in EXACT_ROUTES:
		return EXACT_ROUTES[subpath]

	for prefix, target_prefix in PREFIX_ROUTES:
		if subpath.startswith(prefix):
			name = subpath[len(prefix) :]
			if name:
				return f"{target_prefix}{quote(unquote(name), safe='')}"
			return target_prefix.rstrip("/")

	if subpath.startswith("r/"):
		rest = subpath[len("r/") :].strip("/")
		if rest:
			parts = rest.split("/", 1)
			slug = _doctype_to_slug(parts[0])
			if slug:
				if len(parts) == 2 and parts[1]:
					return f"/app/{slug}/{quote(unquote(parts[1]), safe='')}"
				return f"/app/{slug}"

	if subpath.startswith("report/"):
		report = subpath[len("report/") :].strip("/")
		if report:
			return f"/app/query-report/{quote(unquote(report), safe='')}"

	return "/app/briskrew-home"


def get_context(context):
	request = frappe.local.request
	target = resolve_flow_target(request.path)

	query_string = request.query_string or b""
	if isinstance(query_string, bytes):
		query_string = query_string.decode("utf-8", errors="ignore")
	if query_string:
		target = f"{target}?{query_string}"

	frappe.flags.redirect_location = target
	raise frappe.Redirect
