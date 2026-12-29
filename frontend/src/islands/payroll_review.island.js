import "@fontsource-variable/geist";
import "../index.css";

import { mountVueIsland } from "@framework/ui/island";
import View from "../views/PayrollReview.vue";

export const mount = (el, context) =>
	mountVueIsland(el, { ...context, component: View });
