<template>
	<div class="flex min-h-0 flex-col">
		<div class="border-b border-line bg-surf px-4 md:px-7">
			<nav
				role="tablist"
				:aria-label="__('My leave')"
				class="-mb-px flex gap-5 overflow-x-auto pt-2"
			>
				<button
					v-for="t in tabs"
					:key="t.key"
					type="button"
					role="tab"
					:aria-selected="tab === t.key"
					class="whitespace-nowrap border-b-2 pb-2.5 pt-2 text-[13.5px] font-semibold"
					:class="
						tab === t.key
							? 'border-acc text-ink'
							: 'border-transparent text-ink-2 hover:text-ink'
					"
					@click="setTab(t.key)"
				>
					{{ t.label }}
				</button>
			</nav>
		</div>

		<div class="min-h-0 flex-grow bg-paper px-4 pb-10 md:px-7">
			<div v-if="data" class="mt-4 flex flex-wrap items-center gap-3">
				<div class="mx-auto flex items-center gap-2 text-[13.5px] font-semibold text-ink">
					<button
						type="button"
						class="rounded-md p-1 text-acc hover:bg-side"
						:aria-label="__('Previous period')"
						@click="setPeriod(-1)"
					>
						<Icon name="chevl" :size="16" />
					</button>
					<span class="tabular-nums"
						>{{ periodDate(data.period.from_date) }} –
						{{ periodDate(data.period.to_date) }}</span
					>
					<button
						type="button"
						class="rounded-md p-1 text-acc hover:bg-side"
						:aria-label="__('Next period')"
						@click="setPeriod(1)"
					>
						<Icon name="chevr" :size="16" />
					</button>
				</div>
				<div
					v-if="tab === 'summary'"
					role="group"
					:aria-label="__('View')"
					class="flex rounded-lg border border-line bg-surf p-0.5"
				>
					<button
						v-for="v in views"
						:key="v.key"
						type="button"
						:aria-pressed="view === v.key"
						:title="v.label"
						class="rounded-md p-1.5"
						:class="view === v.key ? 'bg-ink text-surf' : 'text-ink-2 hover:text-ink'"
						@click="setView(v.key)"
					>
						<Icon :name="v.icon" :size="16" /><span class="sr-only">{{
							v.label
						}}</span>
					</button>
				</div>
			</div>

			<p
				v-if="error"
				role="alert"
				class="mt-5 rounded-lg bg-neg-tint px-4 py-3 text-[13.5px] text-neg"
			>
				{{ error }}
			</p>
			<p
				v-if="notice"
				role="status"
				class="mt-4 rounded-lg bg-pos-tint px-4 py-3 text-[13.5px] text-pos"
			>
				{{ notice }}
			</p>
			<p v-if="!data && !error" class="mt-8 text-[13.5px] text-mut">{{ __("Loading…") }}</p>

			<!-- Leave summary -->
			<template v-if="data && tab === 'summary'">
				<section :aria-label="__('Leave balances')" class="mt-4">
					<div
						v-if="data.balances.length"
						class="grid grid-cols-2 gap-3 sm:flex sm:flex-wrap"
					>
						<LeaveBalanceCard
							v-for="c in data.balances"
							:key="c.leave_type"
							:card="c"
						/>
					</div>
					<p
						v-else
						class="rounded-xl border border-line bg-surf px-4 py-5 text-[13.5px] text-ink-2"
					>
						{{
							__(
								"No leave has been allocated to you for this period yet. HR allocates leave at the start of the leave year.",
							)
						}}
					</p>
				</section>

				<LeaveCalendar
					v-if="view === 'calendar'"
					class="mt-4"
					:period="data.period"
					:today="data.today"
					:requests="data.requests"
					:holidays="data.holidays"
				/>

				<template v-else>
					<section
						v-if="data.absent.length"
						:aria-label="__('Absent')"
						class="mt-4 rounded-xl border border-line bg-surf"
					>
						<h2 class="border-b border-line-2 px-4 py-3 text-[14px] font-semibold">
							{{ __("Absent") }}
							<span class="font-normal text-mut"
								>· {{ days(data.absent.length) }}</span
							>
						</h2>
						<ul>
							<li
								v-for="d in data.absent"
								:key="d"
								class="grid grid-cols-[1fr_auto] items-center gap-3 border-b border-line-2 px-4 py-2.5 text-[13.5px] last:border-b-0 sm:grid-cols-[180px_1fr_auto]"
							>
								<span>{{ dayLabel(d) }}</span>
								<span class="hidden text-ink-2 sm:block">{{ days(1) }}</span>
								<a
									:href="islandHref('briskrew-apply-leave', [], { from: d, to: d })"
									class="btn-ghost h-8 text-acc"
									@click.prevent="goToIsland('briskrew-apply-leave', [], { from: d, to: d })"
									>{{ __("Apply leave") }}</a
								>
							</li>
						</ul>
					</section>

					<section
						v-for="part in parts"
						:key="part.key"
						:aria-label="part.title"
						class="mt-4 rounded-xl border border-line bg-surf"
					>
						<header class="flex items-center gap-3 border-b border-line-2 px-4 py-2.5">
							<h2 class="text-[14px] font-semibold">{{ part.title }}</h2>
							<select
								v-model="show"
								class="ml-auto h-8 rounded-lg border border-line bg-surf px-2 py-0 pr-7 text-[12.5px] text-ink"
								:aria-label="__('Show')"
							>
								<option value="all">{{ __("Leave and holidays") }}</option>
								<option value="leave">{{ __("Leave") }}</option>
								<option value="holiday">{{ __("Holidays") }}</option>
							</select>
						</header>
						<ul v-if="part.rows.length">
							<li
								v-for="row in part.rows"
								:key="row.key"
								class="grid grid-cols-[1fr_auto] items-center gap-3 border-b border-line-2 px-4 py-2.5 text-[13.5px] last:border-b-0 sm:grid-cols-[180px_1fr_auto]"
							>
								<span
									class="flex items-center gap-2 tabular-nums"
									:class="row.leave && 'text-acc'"
								>
									<Icon
										v-if="!row.leave"
										name="cal"
										:size="15"
										class="text-mut"
									/>
									<span
										>{{ dayLabel(row.from)
										}}<template v-if="row.to !== row.from">
											<span class="text-mut"> – </span
											>{{ dayLabel(row.to) }}</template
										></span
									>
								</span>
								<span
									v-if="row.leave"
									class="min-w-0 border-l-2 border-warn-bar pl-3"
								>
									<a
										:href="docHref('Leave Application', row.name)"
										class="block truncate font-semibold hover:underline"
										@click.prevent="goToDoc('Leave Application', row.name)"
										>{{ row.title }}</a
									>
									<span class="text-[12px] text-mut">{{ days(row.days) }}</span>
								</span>
								<span v-else class="text-ink">{{ row.title }}</span>
								<span
									v-if="row.leave"
									class="chip justify-self-end"
									:class="STATUS_TONE[row.status]"
									>{{ __(row.status) }}</span
								>
							</li>
						</ul>
						<p v-else class="px-4 py-4 text-[13px] text-mut">{{ part.empty }}</p>
					</section>
				</template>
			</template>

			<!-- Leave requests -->
			<section
				v-if="data && tab === 'requests'"
				:aria-label="__('Leave requests')"
				class="mt-4"
			>
				<div class="mb-3 flex justify-end">
					<select
						v-model="statusFilter"
						class="h-9 rounded-lg border border-line bg-surf px-3 py-0 pr-8 text-[13px] text-ink"
						:aria-label="__('Status')"
					>
						<option value="">{{ __("All requests") }}</option>
						<option v-for="s in statuses" :key="s" :value="s">{{ __(s) }}</option>
					</select>
				</div>
				<div class="overflow-x-auto rounded-xl border border-line bg-surf">
					<table class="w-full min-w-[720px] text-left text-[13.5px]">
						<thead class="border-b border-line-2 text-[12px] font-semibold text-ink-2">
							<tr>
								<th class="px-4 py-2.5">{{ __("Status") }}</th>
								<th class="px-4 py-2.5">{{ __("Leave type") }}</th>
								<th class="px-4 py-2.5">{{ __("Type") }}</th>
								<th class="px-4 py-2.5">{{ __("Leave period") }}</th>
								<th class="px-4 py-2.5">{{ __("Days taken") }}</th>
								<th class="px-4 py-2.5">{{ __("Date of request") }}</th>
								<th class="px-4 py-2.5">{{ __("Approver") }}</th>
								<th class="px-4 py-2.5">
									<span class="sr-only">{{ __("Actions") }}</span>
								</th>
							</tr>
						</thead>
						<tbody>
							<tr
								v-for="r in filteredRequests"
								:key="r.name"
								class="border-b border-line-2 last:border-b-0"
							>
								<td class="px-4 py-2.5">
									<span class="chip" :class="STATUS_TONE[requestStatus(r)]">{{
										__(requestStatus(r))
									}}</span>
								</td>
								<td class="px-4 py-2.5">
									<a
										:href="docHref('Leave Application', r.name)"
										class="font-semibold hover:underline"
										@click.prevent="goToDoc('Leave Application', r.name)"
										>{{ r.leave_type }}</a
									>
								</td>
								<td class="px-4 py-2.5 text-ink-2">
									{{ r.paid ? __("Paid") : __("Unpaid") }}
								</td>
								<td class="px-4 py-2.5 tabular-nums">
									{{ periodDate(r.from_date)
									}}<template v-if="r.to_date !== r.from_date">
										– {{ periodDate(r.to_date) }}</template
									>
								</td>
								<td class="px-4 py-2.5 tabular-nums">
									{{ days(r.total_leave_days) }}
								</td>
								<td class="px-4 py-2.5 tabular-nums text-ink-2">
									{{ periodDate(r.posting_date) }}
								</td>
								<td class="px-4 py-2.5 text-ink-2">
									{{ r.leave_approver_name || r.leave_approver || "—" }}
								</td>
								<td class="whitespace-nowrap px-4 py-2.5 text-right">
									<template v-if="r.can_withdraw">
										<span
											v-if="confirming === r.name"
											class="inline-flex items-center gap-2"
										>
											<span class="text-[12.5px] text-ink-2">{{
												__("Withdraw?")
											}}</span>
											<button
												type="button"
												class="btn-ghost h-8 text-neg"
												:disabled="busy"
												@click="withdraw(r)"
											>
												{{ __("Yes, withdraw") }}
											</button>
											<button
												type="button"
												class="btn-ghost h-8"
												@click="confirming = null"
											>
												{{ __("Keep") }}
											</button>
										</span>
										<button
											v-else
											type="button"
											class="btn-ghost h-8"
											@click="confirming = r.name"
										>
											{{ __("Withdraw") }}
										</button>
									</template>
								</td>
							</tr>
							<tr v-if="!filteredRequests.length">
								<td colspan="8" class="px-4 py-5 text-[13px] text-mut">
									{{ __("No leave requests in this period.") }}
								</td>
							</tr>
						</tbody>
					</table>
				</div>
				<p class="mt-3 text-[12.5px] text-mut">
					{{
						__(
							"You can withdraw a request until it's decided. To cancel approved leave, ask your approver.",
						)
					}}
				</p>
			</section>

			<!-- Holidays -->
			<section v-if="data && tab === 'holidays'" :aria-label="__('Holidays')" class="mt-4">
				<div class="overflow-x-auto rounded-xl border border-line bg-surf">
					<table class="w-full text-left text-[13.5px]">
						<thead class="border-b border-line-2 text-[12px] font-semibold text-ink-2">
							<tr>
								<th class="px-4 py-2.5">{{ __("Name") }}</th>
								<th class="px-4 py-2.5">{{ __("Date") }}</th>
							</tr>
						</thead>
						<tbody>
							<tr
								v-for="h in data.holidays"
								:key="h.date"
								class="border-b border-line-2 last:border-b-0"
								:class="isBefore(h.date, data.today) && 'text-mut'"
							>
								<td class="px-4 py-3">{{ h.name }}</td>
								<td class="px-4 py-3 tabular-nums">
									{{ periodDate(h.date) }}
									<span class="text-mut">{{ weekday(h.date) }}</span>
								</td>
							</tr>
							<tr v-if="!data.holidays.length">
								<td colspan="2" class="px-4 py-5 text-[13px] text-mut">
									{{ __("No holidays in this period.") }}
								</td>
							</tr>
						</tbody>
					</table>
				</div>
			</section>
		</div>
	</div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from "vue";
import Icon from "../components/Icon.vue";
import LeaveBalanceCard from "../components/leave/LeaveBalanceCard.vue";
import LeaveCalendar from "../components/leave/LeaveCalendar.vue";
import { call, messageOf } from "../composables/api.js";
import { __ } from "../composables/i18n.js";
import {
	M,
	STATUS_TONE,
	dayLabel,
	days,
	isBefore,
	loadSummary,
	periodDate,
	requestStatus,
	shiftPeriod,
} from "../composables/leave.js";
import { useNavigate } from "../composables/navigate.js";

const props = defineProps({
	route: { type: Array, default: () => [] },
	query: { type: Object, default: () => ({}) },
});
const emit = defineEmits(["title", "actions"]);

const { islandHref, docHref, goToIsland, goToDoc } = useNavigate();

const tabs = [
	{ key: "summary", label: __("Leave summary") },
	{ key: "requests", label: __("Leave requests") },
	{ key: "holidays", label: __("Holidays") },
];
const views = [
	{ key: "list", label: __("List view"), icon: "list" },
	{ key: "calendar", label: __("Calendar view"), icon: "cal" },
];
const statuses = ["Pending", "Approved", "Rejected", "Cancelled"];

const tab = ref(tabs.some((t) => t.key === props.query?.tab) ? props.query.tab : "summary");
const view = ref(props.query?.view === "calendar" ? "calendar" : "list");
const periodFrom = ref(props.query?.period_from || "");
const periodTo = ref(props.query?.period_to || "");

const data = ref(null);
const error = ref("");
const notice = ref(props.query?.sent ? __("Your leave request has been sent for approval.") : "");
const show = ref("all");
const statusFilter = ref("");
const confirming = ref(null);
const busy = ref(false);

function syncUrlQuery(patch = {}) {
	if (typeof window === "undefined" || !window.history?.replaceState) return;
	const params = new URLSearchParams(window.location.search);
	for (const [k, v] of Object.entries(patch)) {
		if (v === undefined || v === null || v === "") params.delete(k);
		else params.set(k, String(v));
	}
	const qs = params.toString();
	const nextUrl = `${window.location.pathname}${qs ? `?${qs}` : ""}${window.location.hash || ""}`;
	window.history.replaceState({}, "", nextUrl);
}

watch(
	() => props.query,
	(q) => {
		if (!q) return;
		if (q.tab && tabs.some((t) => t.key === q.tab)) tab.value = q.tab;
		if (q.view) view.value = q.view === "calendar" ? "calendar" : "list";
		if (q.period_from && q.period_to) {
			periodFrom.value = q.period_from;
			periodTo.value = q.period_to;
		}
		if (q.sent) notice.value = __("Your leave request has been sent for approval.");
	},
);

let seq = 0;
async function load() {
	const mine = ++seq;
	error.value = "";
	try {
		const period =
			periodFrom.value && periodTo.value
				? { from_date: periodFrom.value, to_date: periodTo.value }
				: null;
		const res = await loadSummary(period);
		if (mine === seq) data.value = res;
	} catch (e) {
		if (mine === seq) error.value = messageOf(e, "Couldn't load your leave.");
	}
}
watch([periodFrom, periodTo], load, { immediate: true });

function setTab(t) {
	tab.value = t;
	syncUrlQuery({ tab: t === "summary" ? undefined : t });
}
function setPeriod(step) {
	const p = shiftPeriod(data.value.period, step);
	periodFrom.value = p.from_date;
	periodTo.value = p.to_date;
	notice.value = "";
	syncUrlQuery({ period_from: p.from_date, period_to: p.to_date, sent: undefined });
}
function setView(v) {
	view.value = v;
	syncUrlQuery({ view: v === "list" ? undefined : v });
}

const weekday = (d) =>
	new Date(String(d).slice(0, 10) + "T00:00:00").toLocaleDateString(undefined, {
		weekday: "short",
	});

const rows = computed(() => {
	if (!data.value) return [];
	const leaves = data.value.requests
		.filter((r) => requestStatus(r) !== "Cancelled")
		.map((r) => ({
			key: r.name,
			leave: true,
			name: r.name,
			from: r.from_date,
			to: r.to_date,
			title: r.leave_type,
			days: r.total_leave_days,
			status: requestStatus(r),
		}));
	const holidays = data.value.holidays.map((h) => ({
		key: `h-${h.date}`,
		leave: false,
		from: h.date,
		to: h.date,
		title: h.name,
	}));
	return [...leaves, ...holidays].filter(
		(r) => show.value === "all" || (show.value === "leave") === r.leave,
	);
});

const parts = computed(() => {
	const today = data.value?.today;
	const upcoming = rows.value.filter((r) => !isBefore(r.to, today));
	const past = rows.value.filter((r) => isBefore(r.to, today));
	return [
		{
			key: "upcoming",
			title: __("Upcoming leave & holidays"),
			rows: upcoming.sort((a, b) => a.from.localeCompare(b.from)),
			empty: __("Nothing coming up in this period."),
		},
		{
			key: "past",
			title: __("Past leave & holidays"),
			rows: past.sort((a, b) => b.from.localeCompare(a.from)),
			empty: __("Nothing earlier in this period."),
		},
	];
});

const filteredRequests = computed(() =>
	(data.value?.requests || []).filter(
		(r) => !statusFilter.value || requestStatus(r) === statusFilter.value,
	),
);

async function withdraw(r) {
	busy.value = true;
	error.value = "";
	notice.value = "";
	try {
		await call(`${M}.withdraw`, { name: r.name });
		confirming.value = null;
		notice.value = __("Your request has been withdrawn.");
		await load();
	} catch (e) {
		error.value = messageOf(e, "Couldn't withdraw the request.");
	} finally {
		busy.value = false;
	}
}

onMounted(() => {
	emit("title", __("My leave"));
	// Do NOT pass leave-period from/to as ApplyLeave query params.
	emit("actions", [
		{
			label: __("Apply leave"),
			icon: "plus",
			onClick: () => goToIsland("briskrew-apply-leave"),
		},
	]);
});
</script>
