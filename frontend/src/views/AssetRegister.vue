<template>
	<div class="flex h-full min-h-0 flex-col">
		<header class="flex flex-wrap items-end gap-3 border-b border-line px-4 pb-4 pt-5 md:px-7">
			<div class="mr-auto">
				<div class="kicker">{{ __("Assets · Register") }}</div>
				<h1 class="mt-1.5 text-[28px] leading-none md:text-[36px]">
					{{ __("Asset register") }}
				</h1>
			</div>
			<a
				:href="reportUrl('Fixed Asset Register')"
				class="btn-ghost"
				@click="onNav($event, reportUrl('Fixed Asset Register'))"
				>{{ __("Fixed asset report") }}</a
			>
			<a
				:href="newDocUrl('Asset Movement')"
				class="btn-ghost"
				@click="onNewDoc($event, 'Asset Movement')"
				>{{ __("Move assets") }}</a
			>
			<a
				:href="newDocUrl('Asset')"
				class="btn-ink"
				@click="onNewDoc($event, 'Asset')"
			>
				<Icon name="plus" :size="15" /> {{ __("New asset") }}
			</a>
		</header>

		<div class="min-h-0 flex-grow overflow-y-auto px-4 pb-10 md:px-7">
			<section
				:aria-label="__('Key numbers')"
				class="mt-5 grid grid-cols-2 gap-3 lg:grid-cols-4"
			>
				<div
					v-for="c in cards"
					:key="c.label"
					class="rounded-xl border border-line bg-surf px-4 py-3.5"
				>
					<div class="text-[12.5px] font-semibold text-ink-2">{{ c.label }}</div>
					<div
						class="mt-1 font-display text-[26px] font-bold leading-tight"
						:class="c.tone"
					>
						{{ c.value }}
					</div>
					<div v-if="c.note" class="text-[12px] text-mut">{{ c.note }}</div>
				</div>
			</section>

			<section
				:aria-label="__('Filters')"
				class="mt-5 flex flex-wrap items-end gap-3 text-[13px]"
			>
				<label class="flex min-w-[220px] flex-grow flex-col gap-1 md:flex-grow-0">
					<span class="font-semibold text-ink-2">{{ __("Search") }}</span>
					<span class="relative">
						<Icon
							name="search"
							:size="15"
							class="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-mut"
						/>
						<input
							v-model="txt"
							type="search"
							:placeholder="__('Name, ID or item')"
							:class="[selectCls, 'pl-9']"
						/>
					</span>
				</label>
				<label class="flex min-w-[170px] flex-col gap-1">
					<span class="font-semibold text-ink-2">{{ __("Category") }}</span>
					<select v-model="category" :class="selectCls">
						<option value="">{{ __("All categories") }}</option>
						<option v-for="c in choices.categories || []" :key="c" :value="c">
							{{ c }}
						</option>
					</select>
				</label>
				<label class="flex min-w-[170px] flex-col gap-1">
					<span class="font-semibold text-ink-2">{{ __("Location") }}</span>
					<select v-model="location" :class="selectCls">
						<option value="">{{ __("All locations") }}</option>
						<option v-for="l in choices.locations || []" :key="l" :value="l">
							{{ l }}
						</option>
					</select>
				</label>
				<label class="flex min-w-[170px] flex-col gap-1">
					<span class="font-semibold text-ink-2">{{ __("Status") }}</span>
					<select v-model="status" :class="selectCls">
						<option value="">{{ __("Any status") }}</option>
						<option v-for="s in statusOptions" :key="s.value" :value="s.value">
							{{ s.label }}
						</option>
					</select>
				</label>
				<button
					v-if="txt || category || location || status"
					type="button"
					class="btn-ghost"
					@click="txt = category = location = status = ''"
				>
					{{ __("Clear") }}
				</button>
			</section>

			<p
				v-if="error"
				role="alert"
				class="mt-5 rounded-lg bg-neg-tint px-4 py-3 text-[13.5px] text-neg"
			>
				{{ error }}
			</p>

			<div
				v-else
				class="mt-4 overflow-x-auto rounded-xl border border-line bg-surf"
				:class="loading && 'opacity-60'"
			>
				<table class="w-full text-[13.5px]">
					<thead>
						<tr class="bg-paper">
							<th :class="th">{{ __("Asset") }}</th>
							<th :class="th">{{ __("Category") }}</th>
							<th :class="th">{{ __("Where · who") }}</th>
							<th :class="th">{{ __("Status") }}</th>
							<th :class="[th, 'text-right']">{{ __("Bought for") }}</th>
							<th :class="[th, 'w-[200px]']">{{ __("Worth now") }}</th>
							<th :class="th">{{ __("Coming up") }}</th>
						</tr>
					</thead>
					<tbody>
						<tr v-if="data && !data.assets.length">
							<td colspan="7" class="px-4 py-10 text-center text-mut">
								{{
									txt || category || location || status
										? __("No assets match these filters.")
										: __("No assets yet.")
								}}
							</td>
						</tr>
						<tr
							v-for="a in data?.assets || []"
							:key="a.name"
							class="border-t border-line-2 hover:bg-paper"
						>
							<td :class="td">
								<a
									:href="assetProfileUrl(a.name)"
									class="font-semibold text-ink hover:text-acc"
									@click="onNav($event, assetProfileUrl(a.name))"
									>{{ a.asset_name }}</a
								>
								<div class="text-[12px] text-mut">{{ a.name }}</div>
							</td>
							<td :class="td">{{ a.asset_category }}</td>
							<td :class="td">
								{{ a.location || "—" }}
								<div v-if="a.custodian" class="text-[12px] text-mut">
									{{ custodianName(a) }}
								</div>
							</td>
							<td :class="td">
								<span class="chip" :class="statusTone(a)">{{
									statusLabel(a)
								}}</span>
							</td>
							<td :class="[td, 'text-right tabular-nums']">
								{{ money(a.net_purchase_amount, data.currency) }}
								<div class="text-[12px] text-mut">{{ day(a.purchase_date) }}</div>
							</td>
							<td :class="td">
								<template v-if="a.docstatus === 1">
									<div class="font-semibold tabular-nums">
										{{ money(a.value_after_depreciation, data.currency) }}
									</div>
									<div
										class="mt-1 h-1.5 w-full max-w-[150px] overflow-hidden rounded-full bg-line-2"
										:title="`${Math.round(worth(a))}% of purchase value`"
									>
										<div
											class="h-full rounded-full bg-acc"
											:style="{ width: worth(a) + '%' }"
										/>
									</div>
								</template>
								<span v-else class="text-mut">—</span>
							</td>
							<td :class="[td, 'text-[12.5px]']">
								<div
									v-if="a.maintenance_due"
									:class="isDue(a.maintenance_due) && 'font-semibold text-warn'"
								>
									{{ __("Maintenance") }} {{ day(a.maintenance_due) }}
								</div>
								<div v-if="a.next_depreciation_date" class="text-ink-2">
									{{ __("Depreciation") }} {{ day(a.next_depreciation_date) }}
								</div>
								<span
									v-if="!a.maintenance_due && !a.next_depreciation_date"
									class="text-mut"
									>—</span
								>
							</td>
						</tr>
					</tbody>
				</table>
			</div>
		</div>
	</div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { call } from "../composables/api.js";
import { day, money } from "../composables/format.js";
import { assetStatusTone, isDue } from "../composables/assets.js";
import { __ } from "../composables/i18n.js";
import Icon from "../components/Icon.vue";

const M = "briskrew.api.inventory";

const props = defineProps({
	route: { type: Array, default: () => [] },
	query: { type: Object, default: () => ({}) },
});
const emit = defineEmits(["title", "actions"]);

const slugify = (dt) => String(dt || "").toLowerCase().trim().replace(/\s+/g, "-");
function withQuery(path, params) {
	const entries = Object.entries(params || {}).filter(([, v]) => v !== undefined && v !== null && v !== "");
	if (!entries.length) return path;
	const qs = new URLSearchParams(entries.map(([k, v]) => [k, String(v)])).toString();
	return `${path}?${qs}`;
}
const newDocUrl = (dt, params) => withQuery(`/desk/${slugify(dt)}/new-${slugify(dt)}`, params);
const reportUrl = (report, params) =>
	withQuery(`/desk/query-report/${encodeURIComponent(report)}`, params);
const assetProfileUrl = (name) => `/desk/briskrew-asset-profile/${encodeURIComponent(name)}`;
const isModifiedClick = (e) => e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0;

function onNav(e, url) {
	if (isModifiedClick(e)) return;
	e.preventDefault();
	if (window.frappe?.set_route) window.frappe.set_route(url);
	else window.location.href = url;
}
function onNewDoc(e, dt, defaults) {
	if (isModifiedClick(e)) return;
	e.preventDefault();
	if (window.frappe?.new_doc) window.frappe.new_doc(dt, defaults);
	else window.location.href = newDocUrl(dt, defaults);
}
function replaceQuery(params) {
	const url = new URL(window.location.href);
	url.search = "";
	for (const [k, v] of Object.entries(params)) {
		if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, String(v));
	}
	const next = url.pathname + url.search + url.hash;
	const cur = window.location.pathname + window.location.search + window.location.hash;
	if (next !== cur) window.history.replaceState(window.history.state, "", next);
}

function messageOf(e, fallback = "Something went wrong.") {
	const own = fallback ? __(fallback) : fallback;
	const text = e?.messages?.filter(Boolean).join(" ") || e?.message || own;
	let t = String(text).replace(/<[^>]+>/g, "").trim();
	if (/Traceback \(most recent call last\)/.test(t)) t = t.split("\n").filter(Boolean).pop() || "";
	t = t.replace(/^(?:[\w.]+\.)?(?:exceptions\.)?\w*(?:Error|Exception)\s*:\s*/, "");
	return t || own;
}

const selectCls =
	"h-9 w-full rounded-lg border border-line bg-surf py-0 pl-3 pr-8 text-[13.5px] text-ink focus:border-acc focus:ring-1 focus:ring-acc";
const th =
	"px-3 py-2.5 text-left text-[11.5px] font-semibold uppercase tracking-[0.08em] text-mut whitespace-nowrap";
const td = "px-3 py-2.5 align-top whitespace-nowrap";

const txt = ref(props.query?.txt || "");
const category = ref(props.query?.asset_category || "");
const location = ref(props.query?.location || "");
const status = ref(props.query?.status || "");

const data = ref(null);
const choices = ref({});
const loading = ref(false);
const error = ref("");
const custodians = ref({});
let unmounted = false;

// Support canonical { value, label } objects from asset_filters(), with plain-string fallback.
const statusOptions = computed(() =>
	(choices.value.statuses || []).map((s) =>
		typeof s === "object" && s !== null
			? { value: s.value, label: s.label ?? s.value }
			: { value: s, label: s },
	),
);

const cards = computed(() => {
	const s = data.value?.summary || {};
	const c = data.value?.currency;
	const dash = (v, f) => (data.value ? f(v) : "—");
	return [
		{
			label: __("Assets"),
			value: dash(s.count, (v) => v),
			note: s.drafts ? `${s.drafts} not submitted` : "",
		},
		{ label: __("Bought for"), value: dash(s.purchase_value, (v) => money(v, c, 0)) },
		{
			label: __("Worth now"),
			value: dash(s.book_value, (v) => money(v, c, 0)),
			note: s.purchase_value
				? `${Math.round((s.book_value / s.purchase_value) * 100)}% of purchase value`
				: "",
		},
		{
			label: __("Maintenance due"),
			value: dash(s.maintenance_due, (v) => v),
			note: s.in_maintenance ? `${s.in_maintenance} in maintenance now` : "",
			tone: s.maintenance_due ? "text-warn" : "",
		},
	];
});

const worth = (a) =>
	a.net_purchase_amount
		? Math.max(0, Math.min(100, (a.value_after_depreciation / a.net_purchase_amount) * 100))
		: 0;
const statusLabel = (a) => (a.docstatus === 0 ? "Draft" : a.status);
const statusTone = (a) => assetStatusTone(statusLabel(a));
const custodianName = (a) => custodians.value[a.custodian] || a.custodian;

async function loadCustodians(list) {
	const ids = [...new Set(list.map((a) => a.custodian).filter(Boolean))].filter(
		(id) => !(id in custodians.value),
	);
	if (!ids.length) return;
	try {
		const rows = await call("frappe.client.get_list", {
			doctype: "Employee",
			filters: { name: ["in", ids] },
			fields: ["name", "employee_name"],
			limit_page_length: ids.length,
		});
		if (unmounted) return;
		for (const r of rows || []) custodians.value[r.name] = r.employee_name;
	} catch {
		// Names are a nicety; the IDs still show.
	}
}

let seq = 0;
async function load() {
	if (unmounted) return;
	const mine = ++seq;
	loading.value = true;
	error.value = "";
	try {
		const res = await call(`${M}.asset_register`, {
			asset_category: category.value || null,
			location: location.value || null,
			status: status.value || null,
			txt: txt.value || null,
		});
		if (mine !== seq || unmounted) return;
		data.value = res;
		loadCustodians(res.assets || []);
	} catch (e) {
		if (mine === seq && !unmounted) error.value = messageOf(e);
	} finally {
		if (mine === seq && !unmounted) loading.value = false;
	}
}

call(`${M}.asset_filters`)
	.then((r) => {
		if (!unmounted) choices.value = r || {};
	})
	.catch(() => {});

// Sync incoming Desk query prop changes in place without stealing focus from search.
watch(
	() => [
		props.query?.txt,
		props.query?.asset_category,
		props.query?.location,
		props.query?.status,
	],
	([t, c, l, s]) => {
		const nt = t || "";
		const nc = c || "";
		const nl = l || "";
		const ns = s || "";
		if (nt !== txt.value) txt.value = nt;
		if (nc !== category.value) category.value = nc;
		if (nl !== location.value) location.value = nl;
		if (ns !== status.value) status.value = ns;
	},
);

let timer = null;
watch(
	[txt, category, location, status],
	([t, c, l, s], old) => {
		replaceQuery({
			...(t && { txt: t }),
			...(c && { asset_category: c }),
			...(l && { location: l }),
			...(s && { status: s }),
		});
		clearTimeout(timer);
		// Typing waits a moment; the dropdowns load at once.
		if (old && t !== old[0]) timer = setTimeout(load, 250);
		else load();
	},
	{ immediate: true },
);

onMounted(() => emit("title", __("Asset register")));
onBeforeUnmount(() => {
	unmounted = true;
	clearTimeout(timer);
});
</script>
