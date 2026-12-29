// Thin wrappers over Frappe's RPC and standard endpoints. Every read and write
// goes through the same server-side permissions and validation Desk uses.

function getCsrfToken() {
	if (typeof window === "undefined") return "";
	return window.frappe?.csrf_token || window.csrf_token || "";
}

function parseServerMessages(raw) {
	if (!raw) return [];
	let list = raw;
	if (typeof raw === "string") {
		try {
			list = JSON.parse(raw);
		} catch {
			return [raw];
		}
	}
	if (!Array.isArray(list)) return [String(list)];
	return list
		.map((entry) => {
			if (typeof entry === "string") {
				try {
					const parsed = JSON.parse(entry);
					return parsed?.message ?? entry;
				} catch {
					return entry;
				}
			}
			return entry?.message ?? String(entry);
		})
		.filter(Boolean);
}

/**
 * Call a whitelisted Frappe RPC method using Desk's CSRF token.
 * Throws an Error with `status`, `messages`, and `exc` on failure.
 */
export async function call(method, args = {}) {
	const headers = {
		Accept: "application/json",
		"Content-Type": "application/json",
		"X-Requested-With": "XMLHttpRequest",
	};
	const token = getCsrfToken();
	if (token) headers["X-Frappe-CSRF-Token"] = token;

	const res = await fetch(`/api/method/${method}`, {
		method: "POST",
		credentials: "same-origin",
		headers,
		body: JSON.stringify(args || {}),
	});

	let data = null;
	try {
		data = await res.json();
	} catch {
		data = null;
	}

	if (!res.ok || data?.exc_type || data?.exc) {
		const messages = parseServerMessages(data?._server_messages);
		const fallback =
			messages.join(" ") ||
			data?.exception ||
			data?.message ||
			`${res.status} ${res.statusText || "Request failed"}`.trim();
		const err = new Error(humanError(String(fallback).replace(/<[^>]+>/g, "")));
		err.status = res.status;
		err.messages = messages;
		err.exc = data?.exc || data?.exception || null;
		err.exc_type = data?.exc_type || null;
		err.raw = data;
		throw err;
	}

	return data ? data.message : undefined;
}

// Server errors arrive as "frappe.exceptions.ValidationError: …" or with a Python traceback;
// people only need the sentence.
export function humanError(text, fallback = "Something went wrong.") {
	let t = String(text || "").trim();
	if (/Traceback \(most recent call last\)/.test(t))
		t = t.split("\n").filter(Boolean).pop() || "";
	t = t.replace(/^(?:[\w.]+\.)?(?:exceptions\.)?\w*(?:Error|Exception)\s*:\s*/, "");
	if (/should be of type '\w+' but got/.test(t))
		t = "Some required information is missing. Fill in the required fields and try again.";
	return t || fallback;
}

export function messageOf(e, fallback) {
	const text = e?.messages?.filter(Boolean).join(" ") || e?.message || fallback;
	return humanError(String(text || "").replace(/<[^>]+>/g, ""), fallback);
}

const metaCache = new Map();

export async function getMeta(doctype) {
	if (metaCache.has(doctype)) return metaCache.get(doctype);
	const res = await call("frappe.desk.form.load.getdoctype", { doctype, with_parent: 0 });
	const docs = res?.docs || res || [];
	const byName = Object.fromEntries(docs.map((d) => [d.name, d]));
	for (const d of docs) metaCache.set(d.name, { meta: d, byName });
	return metaCache.get(doctype);
}

export function metaFromCache(doctype) {
	return metaCache.get(doctype)?.meta;
}

export function listFields(meta) {
	const fields = (meta.fields || []).filter(
		(f) => f.in_list_view && !isLayout(f) && !isTable(f),
	);
	return fields.slice(0, 6);
}

export function titleField(meta) {
	return (
		meta.title_field ||
		(meta.fields || []).find((f) => f.fieldname === "employee_name")?.fieldname ||
		null
	);
}

export const isLayout = (f) =>
	["Section Break", "Column Break", "Tab Break", "HTML", "Heading", "Fold", "Button"].includes(
		f.fieldtype,
	);

export const isTable = (f) => ["Table", "Table MultiSelect"].includes(f.fieldtype);

export function getList(
	doctype,
	{ fields, filters, orFilters, orderBy, start = 0, pageLength = 30 } = {},
) {
	return call("frappe.client.get_list", {
		doctype,
		fields,
		filters,
		...(orFilters ? { or_filters: orFilters } : {}),
		order_by: orderBy,
		limit_start: start,
		limit_page_length: pageLength,
	});
}

export function getCount(doctype, filters) {
	return call("frappe.client.get_count", { doctype, filters });
}

export function getDoc(doctype, name) {
	return call("frappe.client.get", { doctype, name });
}

export function saveDoc(doc) {
	return call("frappe.client.save", { doc });
}

export function searchDoctypes(txt) {
	return call("frappe.client.get_list", {
		doctype: "DocType",
		filters: {
			istable: 0,
			name: ["like", `%${txt}%`],
			module: ["in", ["HR", "Payroll", "Setup", "Core", "Desk", "Contacts", "Projects"]],
		},
		fields: ["name", "module"],
		limit_page_length: 8,
		order_by: "name asc",
	});
}

export function searchEmployees(txt) {
	return call("frappe.client.get_list", {
		doctype: "Employee",
		filters: { status: "Active" },
		or_filters: { employee_name: ["like", `%${txt}%`], name: ["like", `%${txt}%`] },
		fields: ["name", "employee_name", "designation", "department"],
		limit_page_length: 6,
	});
}
