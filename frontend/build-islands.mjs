import { buildIslands } from "@framework/ui/vite/island";

const args = process.argv.slice(2);
const production = args.includes("--production");
const watch = args.includes("--watch");

await buildIslands({
	app: "briskrew",
	root: import.meta.dirname,
	entries: {
		"briskrew.home": "./src/islands/home.island.js",
		"briskrew.inbox": "./src/islands/inbox.island.js",
		"briskrew.my_leave": "./src/islands/my_leave.island.js",
		"briskrew.apply_leave": "./src/islands/apply_leave.island.js",
		"briskrew.attendance": "./src/islands/attendance.island.js",
		"briskrew.people": "./src/islands/people.island.js",
		"briskrew.leave_policies": "./src/islands/leave_policies.island.js",
		"briskrew.payroll_review": "./src/islands/payroll_review.island.js",
		"briskrew.stock_levels": "./src/islands/stock_levels.island.js",
		"briskrew.item_profile": "./src/islands/item_profile.island.js",
		"briskrew.asset_register": "./src/islands/asset_register.island.js",
		"briskrew.asset_profile": "./src/islands/asset_profile.island.js",
	},
	tailwindPlugins: ["../../tailwind-briskrew.mjs"],
	production,
	watch,
});
