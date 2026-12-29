// Plain Tailwind v3 plugin supplying briskrew's Cobalt & Lime tokens and
// missing borderRadius utilities to @framework/ui/vite/island builds.
export default {
	handler() {},
	config: {
		theme: {
			extend: {
				colors: {
					paper: "#F2F4F9",
					side: "#E7EBF4",
					surf: "#FDFDFF",
					ink: { DEFAULT: "#0E1433", 2: "#394264", nav: "#1F2750", navtext: "#9AA3C7" },
					mut: "#5A6384",
					line: { DEFAULT: "#D5DBE8", 2: "#E5E9F2" },
					acc: { DEFAULT: "#2B3FE0", tint: "#E2E6FF", hover: "#1C2BA8" },
					lime: "#C9F24B",
					sky: { top: "#BFDDF5", mid: "#D3DDF4", end: "#B9C6E8" },
					pos: { DEFAULT: "#16794A", tint: "#DAF3E5" },
					neg: { DEFAULT: "#C0262D", tint: "#FCE0E1" },
					warn: { DEFAULT: "#8A5700", tint: "#FFEFC4", bar: "#E9A23B" },
				},
				fontFamily: {
					display: ["'Geist Variable'", "system-ui", "sans-serif"],
					body: ["'Geist Variable'", "system-ui", "sans-serif"],
				},
				borderRadius: {
					sm: "0.125rem",
					"2xl": "1rem",
					"3xl": "1.5rem",
				},
			},
		},
	},
};
