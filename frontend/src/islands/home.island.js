import "@fontsource-variable/geist";
import "../index.css";

import { mountVueIsland } from "@framework/ui/island";
import View from "../views/Home.vue";

export const mount = (el, context) =>
	mountVueIsland(el, { ...context, component: View });
