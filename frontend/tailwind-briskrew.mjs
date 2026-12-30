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
					display: ["'Geist Variable'", "'Geist'", "-apple-system", "BlinkMacSystemFont", "system-ui", "sans-serif"],
					body: ["'Geist Variable'", "'Geist'", "-apple-system", "BlinkMacSystemFont", "system-ui", "sans-serif"],
				},
				borderRadius: {
					none: "0px",
					sm: "0.125rem",
					DEFAULT: "0.25rem",
					md: "0.375rem",
					lg: "0.5rem",
					xl: "0.75rem",
					"2xl": "1rem",
					"3xl": "1.5rem",
					full: "9999px",
				},
				boxShadow: {
					sm: "0 1px 2px 0 rgb(0 0 0 / 0.05)",
					DEFAULT: "0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1)",
					md: "0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1)",
					lg: "0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1)",
					xl: "0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1)",
					"2xl": "0 25px 50px -12px rgb(0 0 0 / 0.25)",
					inner: "inset 0 2px 4px 0 rgb(0 0 0 / 0.05)",
					none: "none",
				},
			},
		},
	},
};
