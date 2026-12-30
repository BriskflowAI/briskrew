<template>
	<div class="relative flex h-full min-h-0 flex-col px-4 md:px-7 pt-6">
		<header class="flex flex-wrap items-end gap-3">
			<div class="mr-auto">
				<h1 class="text-[40px] leading-none">{{ __("People") }}</h1>
				<p class="mt-1.5 text-[14px] text-mut">
					{{
						loading
							? __("Loading…")
							: view === "everyone"
							  ? peopleSummary
							  : `${rows.length} ${viewLabel.toLowerCase()}`
					}}
				</p>
			</div>
			<a
				v-if="canReadEmployee"
				:href="listUrl('Employee')"
				class="btn-ghost"
				@click="onNav($event, listUrl('Employee'))"
				>{{ __("Table view") }}</a
			>
			<a
				v-if="canCreateEmployee"
				:href="newDocUrl('Employee')"
				class="btn-ink"
				@click="onNewDoc($event, 'Employee')"
				><Icon name="plus" :size="15" /> {{ __("Add person") }}</a
			>
		</header>

		<div
			class="mt-4 flex flex-wrap items-center gap-1"
			role="tablist"
			:aria-label="__('Views')"
		>
			<button
				v-for="v in views"
				:key="v.key"
				type="button"
				role="tab"
				:aria-selected="view === v.key"
				class="h-[30px] rounded-[7px] px-3 text-[13.5px]"
				:class="
					view === v.key
						? 'bg-surf font-bold text-ink shadow-[inset_0_0_0_1px] shadow-line'
						: 'font-medium text-ink-2 hover:bg-surf/60'
				"
				@click="setView(v.key)"
			>
				{{ v.label }}
			</button>
			<label
				class="ml-auto flex h-9 w-[260px] items-center gap-2 rounded-lg border border-line bg-surf px-2.5"
			>
				<Icon name="search" :size="15" class="text-mut" />
				<input
					v-model="search"
					type="text"
					:aria-label="__('Search people')"
					:placeholder="__('Name, ID or role…')"
					class="h-full flex-grow border-0 bg-transparent p-0 text-[13.5px] focus:ring-0"
				/>
			</label>
		</div>

		<p
			v-if="error"
			role="alert"
			class="mt-4 rounded-lg bg-neg-tint px-4 py-3 text-[13.5px] text-neg"
		>
			{{ error }}
		</p>

		<div class="mt-3 min-h-0 flex-grow overflow-y-auto pb-8" :class="peek && 'mr-[430px]'">
			<table class="w-full border-collapse">
				<thead class="sticky top-0 z-10 bg-paper">
					<tr>
						<th :class="th">{{ __("Person") }}</th>
						<th :class="th">{{ __("Role") }}</th>
						<th :class="th">{{ __("Manager") }}</th>
						<th :class="th">{{ __("Today") }}</th>
						<th :class="th">{{ __("Tenure") }}</th>
						<th :class="th">{{ __("Coming up") }}</th>
					</tr>
				</thead>
				<tbody>
					<template v-for="g in groups" :key="g.department">
						<tr>
							<td colspan="6" class="border-b border-line-2 px-3 pb-1.5 pt-4">
								<span class="chip bg-acc-tint text-acc">{{
									dept(g.department) || __("No department")
								}}</span>
								<span class="ml-2 text-[12.5px] text-mut">{{
									g.rows.length
								}}</span>
							</td>
						</tr>
						<tr
							v-for="p in g.rows"
							:key="p.name"
							tabindex="0"
							class="cursor-pointer border-b border-line-2 hover:bg-surf focus:bg-acc-tint focus:outline-none"
							:class="peek === p.name && 'bg-surf'"
							@click="openPeek(p.name)"
							@keydown.enter="openPeek(p.name)"
						>
							<td :class="td">
								<span class="flex items-center gap-2.5 font-semibold">
									<img
										v-if="p.image"
										:src="p.image"
										alt=""
										class="h-7 w-7 rounded-full object-cover"
									/>
									<Avatar v-else :label="p.employee_name" :size="28" />
									{{ p.employee_name }}
								</span>
							</td>
							<td :class="[td, 'text-ink-2']">{{ p.designation || "—" }}</td>
							<td :class="[td, 'text-ink-2']">
								<span v-if="p.manager_name" class="flex items-center gap-2"
									><Avatar :label="p.manager_name" :size="20" />{{
										first(p.manager_name)
									}}</span
								>
								<span v-else class="text-mut">—</span>
							</td>
							<td :class="td">
								<span v-if="p.today" class="chip" :class="todayTone(p.today)">
									{{ todayLabel(p.today) }}
								</span>
								<span
									v-else
									class="inline-flex items-center gap-1.5 text-[12.5px] text-ink-2"
									><span class="h-1.5 w-1.5 rounded-full bg-pos" />{{
										__("In")
									}}</span
								>
							</td>
							<td :class="[td, 'tabular-nums text-ink-2']">
								{{ tenure(p.tenure_days) }}
							</td>
							<td :class="td">
								<span
									v-if="p.next"
									:class="
										p.next.kind === 'probation' || p.next.kind === 'leaving'
											? 'font-semibold text-warn'
											: 'text-ink-2'
									"
								>
									{{ p.next.label }} · {{ when(p.next) }}
								</span>
							</td>
						</tr>
					</template>
				</tbody>
			</table>
			<div v-if="!loading && !rows.length && !error" class="px-6 py-14 text-center">
				<p class="font-display text-[20px] font-bold">{{ emptyTitle }}</p>
				<p class="mt-2 text-[13.5px] text-mut">
					{{
						search
							? __("Try a shorter search.")
							: __("People show up here as their records change.")
					}}
				</p>
			</div>
		</div>

		<!-- Profile peek -->
		<aside
			v-if="peek"
			:aria-label="profile?.employee.employee_name || __('Profile')"
			class="absolute bottom-3.5 right-3.5 top-3.5 flex w-[415px] flex-col overflow-hidden rounded-2xl border border-line bg-surf shadow-[-24px_0_48px_-24px_rgba(14,20,51,0.2)]"
		>
			<div class="flex items-center gap-1.5 border-b border-line-2 px-3.5 py-3">
				<span class="flex-grow text-[12.5px] text-mut"
					>{{ __("People /") }} {{ dept(profile?.employee.department) || "…" }}</span
				>
				<a
					:href="docUrl('Employee', peek)"
					:aria-label="__('Open full profile')"
					class="flex h-8 w-8 items-center justify-center rounded-md text-ink-2 hover:bg-side"
					@click="onNav($event, docUrl('Employee', peek))"
					><Icon name="expand" :size="16"
				/></a>
				<button
					type="button"
					:aria-label="__('Close')"
					class="flex h-8 w-8 items-center justify-center rounded-md text-ink-2 hover:bg-side"
					@click="closePeek"
				>
					✕
				</button>
			</div>
			<div v-if="!profile" class="p-6 text-[13.5px] text-mut">{{ __("Loading…") }}</div>
			<div v-else class="flex flex-col gap-5 overflow-y-auto px-6 py-5">
				<div class="flex items-end gap-4">
					<img
						v-if="profile.employee.image"
						:src="profile.employee.image"
						alt=""
						class="h-16 w-16 rounded-full object-cover"
					/>
					<Avatar v-else :label="profile.employee.employee_name" :size="64" />
					<div class="min-w-0">
						<h2 class="truncate text-[28px] leading-none">
							{{ profile.employee.employee_name }}
						</h2>
						<div class="mt-1.5 text-[13.5px] text-ink-2">
							{{ profile.employee.designation || "—" }}
						</div>
					</div>
				</div>
				<div class="flex flex-wrap gap-1.5">
					<span v-if="profile.employee.department" class="chip bg-acc-tint text-acc">{{
						dept(profile.employee.department)
					}}</span>
					<span v-if="profile.today" class="chip" :class="todayTone(profile.today)">{{
						todayLabel(profile.today)
					}}</span>
					<span
						v-if="profile.employee.employment_type"
						class="chip bg-line-2 text-ink-2"
						>{{ profile.employee.employment_type }}</span
					>
					<span
						v-if="profile.employee.status !== 'Active'"
						class="chip bg-warn-tint text-warn"
						>{{ profile.employee.status }}</span
					>
				</div>

				<dl class="text-[13.5px]">
					<div
						v-for="row in facts"
						:key="row[0]"
						class="grid grid-cols-[120px_minmax(0,1fr)] gap-2 border-b border-line-2 py-2"
					>
						<dt class="text-mut">{{ row[0] }}</dt>
						<dd class="min-w-0 break-words font-medium">
							<a
								v-if="row[2]"
								:href="row[2]"
								class="text-acc"
								@click="onNav($event, row[2])"
								>{{ row[1] }}</a
							>
							<a v-else-if="row[3]" :href="row[3]" class="text-acc">{{ row[1] }}</a>
							<template v-else>{{ row[1] }}</template>
						</dd>
					</div>
				</dl>

				<section v-if="profile.balances.length">
					<div class="kicker mb-2">{{ __("Time off left") }}</div>
					<div
						class="flex flex-wrap overflow-hidden rounded-xl border-[1.5px] border-dashed border-line"
					>
						<div
							v-for="b in profile.balances"
							:key="b.leave_type"
							class="min-w-[110px] flex-1 border-r-[1.5px] border-dashed border-line px-3 py-2.5 last:border-r-0"
						>
							<div
								class="font-display text-[26px] font-bold leading-none tabular-nums"
							>
								{{ num(b.remaining) }}
							</div>
							<div class="mt-1 text-[12px] text-ink-2">
								{{ b.leave_type }}
								<span class="text-mut">{{ __("of") }} {{ num(b.total) }}</span>
							</div>
							<div v-if="b.pending" class="mt-0.5 text-[11.5px] text-warn">
								{{ num(b.pending) }} {{ __("pending") }}{{ " " }}
							</div>
						</div>
					</div>
				</section>

				<section v-if="profile.reports.length">
					<div class="kicker mb-2">{{ __("Team (") }}{{ profile.reports.length }})</div>
					<ul class="flex flex-col gap-1.5">
						<li v-for="r in profile.reports" :key="r.name">
							<button
								type="button"
								class="flex w-full items-center gap-2 text-left text-[13.5px] hover:text-acc"
								@click="openPeek(r.name)"
							>
								<Avatar :label="r.employee_name" :size="22" />
								<span class="font-medium">{{ r.employee_name }}</span>
								<span class="truncate text-[12px] text-mut">{{
									r.designation
								}}</span>
							</button>
						</li>
					</ul>
				</section>

				<section class="flex flex-wrap gap-2">
					<a
						v-if="canCreateLeaveApp"
						:href="newDocUrl('Leave Application', { employee: peek })"
						class="btn-ghost h-8 text-[13px]"
						@click="onNewDoc($event, 'Leave Application', { employee: peek })"
						>{{ __("Request leave") }}</a
					>
					<a
						v-if="canReadLeaveApp"
						:href="listUrl('Leave Application', { employee: peek })"
						class="btn-ghost h-8 text-[13px]"
						@click="onNav($event, listUrl('Leave Application', { employee: peek }))"
						>{{ __("Leave history") }}</a
					>
					<a
						v-if="canReadSalarySlip"
						:href="listUrl('Salary Slip', { employee: peek })"
						class="btn-ghost h-8 text-[13px]"
						@click="onNav($event, listUrl('Salary Slip', { employee: peek }))"
						>{{ __("Payslips") }}</a
					>
					<a
						v-if="canReadAttendance"
						:href="listUrl('Attendance', { employee: peek })"
						class="btn-ghost h-8 text-[13px]"
						@click="onNav($event, listUrl('Attendance', { employee: peek }))"
						>{{ __("Attendance") }}</a
					>
				</section>
			</div>
		</aside>
	</div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { call } from "../composables/api.js";
import { dept } from "../composables/format.js";
import { __ } from "../composables/i18n.js";
import Icon from "../components/Icon.vue";
import Avatar from "../components/Avatar.vue";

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
const listUrl = (dt, params) => withQuery(`/desk/${slugify(dt)}`, params);
const docUrl = (dt, name, params) => withQuery(`/desk/${slugify(dt)}/${encodeURIComponent(name)}`, params);
const newDocUrl = (dt, params) => withQuery(`/desk/${slugify(dt)}/new-${slugify(dt)}`, params);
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
function updateQuery(patch) {
	const url = new URL(window.location.href);
	for (const [k, v] of Object.entries(patch)) {
		if (v === undefined || v === null || v === "") url.searchParams.delete(k);
		else url.searchParams.set(k, String(v));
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

function parseDate(d) {
	if (!d) return null;
	const s = String(d).slice(0, 10);
	const [y, m, day] = s.split("-").map(Number);
	if (!y || !m || !day) return null;
	return new Date(y, m - 1, day);
}
const formatDate = (d, opts) => {
	const dt = parseDate(d);
	return dt ? dt.toLocaleDateString(undefined, opts) : "";
};
const isSameDay = (a, b) => String(a || "").slice(0, 10) === String(b || "").slice(0, 10);
function nextDayLabel(d) {
	const dt = parseDate(d);
	if (!dt) return "";
	dt.setDate(dt.getDate() + 1);
	return dt.toLocaleDateString(undefined, { weekday: "short", day: "numeric" });
}
function todayIso() {
	const now = new Date();
	const y = now.getFullYear();
	const m = String(now.getMonth() + 1).padStart(2, "0");
	const d = String(now.getDate()).padStart(2, "0");
	return `${y}-${m}-${d}`;
}

const canReadEmployee = computed(() => Boolean(window.frappe?.model?.can_read?.("Employee")));
const canCreateEmployee = computed(() => Boolean(window.frappe?.model?.can_create?.("Employee")));
const canReadLeaveApp = computed(() => Boolean(window.frappe?.model?.can_read?.("Leave Application")));
const canCreateLeaveApp = computed(() => Boolean(window.frappe?.model?.can_create?.("Leave Application")));
const canReadSalarySlip = computed(() => Boolean(window.frappe?.model?.can_read?.("Salary Slip")));
const canReadAttendance = computed(() => Boolean(window.frappe?.model?.can_read?.("Attendance")));

const views = [
	{ key: "everyone", label: "Everyone" },
	{ key: "away", label: "Away today" },
	{ key: "joining", label: "Joining" },
	{ key: "probation", label: "On probation" },
	{ key: "leaving", label: "Leaving" },
];
const th =
	"px-3 py-2.5 text-left text-[11.5px] font-semibold uppercase tracking-[0.08em] text-mut border-b border-line";
const td = "px-3 h-11 text-[13.5px] whitespace-nowrap";

const readView = () => props.query?.view || "everyone";
const readPeek = () => props.query?.peek || props.route?.[0] || null;

const view = ref(readView());
const search = ref("");
const rows = ref([]);
const departments = ref({});
const peopleSummary = computed(() => {
	const n = rows.value.length;
	const teams = Object.keys(departments.value).length;
	return `${n} ${n === 1 ? "person" : "people"} in ${teams} ${teams === 1 ? "team" : "teams"}`;
});
const loading = ref(true);
const error = ref("");
const peek = ref(readPeek());
const profile = ref(null);

const viewLabel = computed(() => views.find((v) => v.key === view.value)?.label || "");
const groups = computed(() => {
	const map = new Map();
	for (const r of rows.value) {
		const k = r.department || "";
		if (!map.has(k)) map.set(k, []);
		map.get(k).push(r);
	}
	return [...map.entries()].map(([department, list]) => ({ department, rows: list }));
});
const emptyTitle = computed(
	() =>
		({
			away: "Everyone's in today",
			joining: "Nobody joining soon",
			probation: "Nobody on probation",
			leaving: "Nobody leaving",
		})[view.value] || (search.value ? "No one matches" : "No people yet"),
);

const first = (n) => String(n || "").split(" ")[0];
const num = (n) => Number(n || 0).toLocaleString(undefined, { maximumFractionDigits: 1 });
function tenure(days) {
	if (days === null || days === undefined || days < 0) return days < 0 ? "Not started" : "—";
	const y = Math.floor(days / 365);
	const m = Math.floor((days % 365) / 30);
	return y ? `${y}y ${m}m` : `${m}m`;
}
function when(n) {
	if (n.in_days === 0) return "today";
	if (n.in_days === 1) return "tomorrow";
	return n.in_days < 7
		? formatDate(n.date, { weekday: "short" })
		: formatDate(n.date, { day: "numeric", month: "short" });
}
function todayLabel(t) {
	if (t.kind === "remote") return "Remote";
	if (t.kind === "half") return "Half day";
	const until =
		t.until && !isSameDay(t.until, todayIso())
			? ` · back ${nextDayLabel(t.until)}`
			: "";
	return `${t.pending ? "Away (pending)" : "Away"}${until}`;
}
const todayTone = (t) =>
	t.kind === "remote"
		? "bg-line-2 text-ink-2"
		: t.kind === "half"
		  ? "bg-warn-tint text-warn"
		  : "bg-neg-tint text-neg";

const facts = computed(() => {
	const e = profile.value?.employee || {};
	const d = (x) => (x ? formatDate(x, { day: "numeric", month: "short", year: "numeric" }) : null);
	const out = [
		[
			"Reports to",
			profile.value?.manager?.employee_name,
			profile.value?.manager ? docUrl("Employee", profile.value.manager.name) : null,
		],
		["Joined", d(e.date_of_joining)],
		["Probation ends", d(e.final_confirmation_date)],
		["Last day", d(e.relieving_date)],
		["Branch", e.branch],
		[
			"Email",
			e.company_email || e.personal_email,
			null,
			e.company_email || e.personal_email
				? `mailto:${e.company_email || e.personal_email}`
				: null,
		],
		["Phone", e.cell_number, null, e.cell_number ? `tel:${e.cell_number}` : null],
		["Shift", e.default_shift],
		["Leave approver", e.leave_approver],
		["Salary structure", profile.value?.salary_structure?.salary_structure],
		["Employee ID", e.name],
	];
	return out.filter((r) => r[1]);
});

let seq = 0;
async function load() {
	const mine = ++seq;
	loading.value = true;
	error.value = "";
	try {
		const res = await call("briskrew.api.people.get_directory", {
			view: view.value,
			search: search.value || null,
		});
		if (mine !== seq) return;
		rows.value = res.employees || [];
		departments.value = res.departments || {};
	} catch (e) {
		if (mine === seq) error.value = messageOf(e, "Couldn't load people.");
	} finally {
		if (mine === seq) loading.value = false;
	}
}

let profileSeq = 0;
async function loadProfile(name) {
	const mine = ++profileSeq;
	profile.value = null;
	if (!name) return;
	try {
		const res = await call("briskrew.api.people.get_profile", { employee: name });
		if (mine === profileSeq && peek.value === name) profile.value = res;
	} catch (e) {
		if (mine === profileSeq) {
			error.value = messageOf(e, "Couldn't load this profile.");
			peek.value = null;
			updateQuery({ peek: null });
		}
	}
}

function openPeek(name) {
	peek.value = name;
	updateQuery({ peek: name });
	loadProfile(name);
}

function closePeek() {
	peek.value = null;
	profile.value = null;
	updateQuery({ peek: null });
}

function setView(v) {
	view.value = v;
	updateQuery({ view: v === "everyone" ? null : v });
	load();
}

// Keep search text and scroll intact when Desk updates route/query props in place.
watch(
	() => [props.query?.view, props.query?.peek, props.route?.[0]],
	() => {
		const nextView = readView();
		if (nextView !== view.value) {
			view.value = nextView;
			load();
		}
		const nextPeek = readPeek();
		if (nextPeek !== peek.value) {
			peek.value = nextPeek;
			if (nextPeek) loadProfile(nextPeek);
			else profile.value = null;
		}
	},
);

let timer;
watch(search, () => {
	clearTimeout(timer);
	timer = setTimeout(load, 250);
});

function onKey(e) {
	if (e.key === "Escape" && peek.value) closePeek();
}
onMounted(() => {
	emit("title", __("People"));
	load();
	if (peek.value) loadProfile(peek.value);
	window.addEventListener("keydown", onKey);
});
onBeforeUnmount(() => {
	clearTimeout(timer);
	window.removeEventListener("keydown", onKey);
});
</script>
