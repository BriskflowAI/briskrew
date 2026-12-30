import { useHost } from "@framework/ui/island";

export function slugify(str) {
	return String(str || "")
		.trim()
		.toLowerCase()
		.replace(/[\s_]+/g, "-")
		.replace(/[^a-z0-9-]/g, "")
		.replace(/-+/g, "-")
		.replace(/^-|-$/g, "");
}

function buildQuery(query) {
	if (!query || typeof query !== "object") return "";
	const params = new URLSearchParams();
	for (const [k, v] of Object.entries(query)) {
		if (v === undefined || v === null || v === "") continue;
		params.set(k, String(v));
	}
	const s = params.toString();
	return s ? `?${s}` : "";
}

function normalizeSubRoute(subRoute) {
	if (!subRoute) return [];
	return (Array.isArray(subRoute) ? subRoute : [subRoute])
		.filter((s) => s !== undefined && s !== null && s !== "")
		.map((s) => encodeURIComponent(String(s)));
}

function safeHost(explicitHost) {
	if (explicitHost) return explicitHost;
	try {
		return useHost?.() || null;
	} catch {
		return null;
	}
}

export function islandHref(pageSlug, subRoute = [], query = {}) {
	const slug = slugify(pageSlug);
	const parts = normalizeSubRoute(subRoute);
	const base = parts.length ? `/desk/${slug}/${parts.join("/")}` : `/desk/${slug}`;
	return `${base}${buildQuery(query)}`;
}

export function docHref(doctype, name, query = {}) {
	const slug = slugify(doctype);
	if (!name || name === "new") {
		return `/desk/${slug}/new-${slug}-1${buildQuery(query)}`;
	}
	return `/desk/${slug}/${encodeURIComponent(String(name))}${buildQuery(query)}`;
}

export function listHref(doctype, query = {}) {
	return `/desk/${slugify(doctype)}${buildQuery(query)}`;
}

export function reportHref(report, query = {}) {
	return `/desk/query-report/${encodeURIComponent(String(report || ""))}${buildQuery(query)}`;
}

function navigateTo(url, routeParts, query, explicitHost) {
	const host = safeHost(explicitHost);
	if (host && typeof host.navigate === "function") {
		host.navigate(url);
		return;
	}
	if (typeof window !== "undefined" && window.frappe?.set_route) {
		const qs = buildQuery(query);
		if (qs && window.frappe.route_options !== undefined && query && typeof query === "object") {
			// For Desk route navigation with query params, push full URL cleanly so query survives
			if (window.location?.origin) {
				window.history.pushState({}, "", url);
				if (typeof window.frappe.route?.parse === "function") {
					window.frappe.set_route(routeParts);
					return;
				}
			}
		}
		if (!qs && Array.isArray(routeParts) && routeParts.length) {
			window.frappe.set_route(routeParts);
			return;
		}
		window.location.href = url;
		return;
	}
	if (typeof window !== "undefined") {
		window.location.href = url;
	}
}

export function goToIsland(pageSlug, subRoute = [], query = {}, host = null) {
	const slug = slugify(pageSlug);
	const rawSub = !subRoute
		? []
		: (Array.isArray(subRoute) ? subRoute : [subRoute]).filter(
				(s) => s !== undefined && s !== null && s !== "",
			);
	const url = islandHref(slug, rawSub, query);
	navigateTo(url, [slug, ...rawSub], query, host);
}

export function goToDoc(doctype, name, query = {}, host = null) {
	const slug = slugify(doctype);
	if (!name || name === "new") {
		if (typeof window !== "undefined" && window.frappe?.new_doc) {
			window.frappe.new_doc(doctype);
			return;
		}
		navigateTo(docHref(doctype, "new", query), [slug, `new-${slug}-1`], query, host);
		return;
	}
	navigateTo(docHref(doctype, name, query), [slug, String(name)], query, host);
}

export function goToList(doctype, query = {}, host = null) {
	const slug = slugify(doctype);
	navigateTo(listHref(doctype, query), ["List", doctype], query, host);
}

export function goToReport(report, query = {}, host = null) {
	navigateTo(reportHref(report, query), ["query-report", String(report || "")], query, host);
}

export function goToUrl(url, host = null) {
	const resolved = safeHost(host);
	if (resolved && typeof resolved.navigate === "function") {
		resolved.navigate(url);
		return;
	}
	if (typeof window !== "undefined") {
		window.location.href = url;
	}
}

export function useNavigate(explicitHost = null) {
	const host = safeHost(explicitHost);
	return {
		slugify,
		islandHref,
		docHref,
		listHref,
		reportHref,
		goToIsland: (pageSlug, subRoute = [], query = {}) =>
			goToIsland(pageSlug, subRoute, query, host),
		goToDoc: (doctype, name, query = {}) => goToDoc(doctype, name, query, host),
		goToList: (doctype, query = {}) => goToList(doctype, query, host),
		goToReport: (report, query = {}) => goToReport(report, query, host),
		goToUrl: (url) => goToUrl(url, host),
	};
}
