from urllib.parse import quote, unquote

import frappe

no_cache = 1

EXACT_ROUTES = {
	"": "/desk/briskrew-home",
	"inbox": "/desk/briskrew-inbox",
	"leave": "/desk/briskrew-my-leave",
	"leave/apply": "/desk/briskrew-apply-leave",
	"attendance": "/desk/briskrew-attendance",
	"people": "/desk/briskrew-people",
	"leave-policies": "/desk/briskrew-leave-policies",
	"payroll-review": "/desk/briskrew-payroll-review",
	"stock-levels": "/desk/briskrew-stock-levels",
	"asset-register": "/desk/briskrew-asset-register",
	"org-chart": "/desk/organizational-chart",
	"team-updates": "/desk/team-updates",
}

PREFIX_ROUTES = (
	("payroll-review/", "/desk/briskrew-payroll-review/"),
	("payroll/", "/desk/briskrew-payroll-review/"),
	("item/", "/desk/briskrew-item-profile/"),
	("asset/", "/desk/briskrew-asset-profile/"),
)


def _doctype_to_slug(doctype: str) -> str:
	"""Convert a DocType name (e.g. 'Leave Application') into its Desk URL slug."""
	return frappe.scrub(unquote(doctype).strip()).replace("_", "-")


def resolve_flow_target(path: str) -> str:
	"""Map a legacy /flow path onto its Desk /desk/* target."""
	raw = (path or "").strip()
	if raw == "/flow" or raw == "/flow/":
		return "/desk/briskrew-home"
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
					return f"/desk/{slug}/{quote(unquote(parts[1]), safe='')}"
				return f"/desk/{slug}"

	if subpath.startswith("report/"):
		report = subpath[len("report/") :].strip("/")
		if report:
			return f"/desk/query-report/{quote(unquote(report), safe='')}"

	return "/desk/briskrew-home"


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
