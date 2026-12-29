import { reactive, ref } from "vue";

const messages = reactive({});
export const lang = ref(
	(typeof window !== "undefined" && (window.frappe?.boot?.lang || document.documentElement.lang)) ||
		"en",
);
const RTL = ["ar", "he", "fa", "ur", "ps", "ku", "dv", "yi"];

export async function loadTranslations(code) {
	lang.value = code || "en";
	const base = lang.value.split("-")[0];
	if (typeof document !== "undefined") {
		document.documentElement.lang = lang.value;
		document.documentElement.dir = RTL.includes(base) ? "rtl" : "ltr";
	}
	if (base === "en") return;
	try {
		const res = await fetch(
			`/api/method/briskrew.api.api.translations?lang=${encodeURIComponent(lang.value)}`,
			{ credentials: "same-origin" },
		);
		Object.assign(messages, (await res.json()).message || {});
	} catch {
		/* stay in English */
	}
}

// __("Leave {0}", [name]) — delegates to Desk's window.__ / frappe._ when available.
export function __(text, args, context) {
	const raw = String(text ?? "");
	if (typeof window !== "undefined") {
		const deskFn =
			typeof window.__ === "function"
				? window.__
				: typeof window.frappe?._ === "function"
					? window.frappe._
					: null;
		if (deskFn && deskFn !== __) {
			try {
				return deskFn(raw, args, context);
			} catch {
				/* fall through to local catalogue */
			}
		}
	}
	let s = (context && messages[`${raw}:${context}`]) || messages[raw] || raw;
	if (args != null) {
		for (const [i, a] of [].concat(args).entries()) s = s.replaceAll(`{${i}}`, a ?? "");
	}
	return s;
}
