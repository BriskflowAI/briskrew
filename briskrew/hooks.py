app_name = "briskrew"
app_title = "briskrew"
app_publisher = "briskrew"
app_description = "Modern HR, Stock and Assets UI built with Vue Islands for Frappe v16"
app_license = "GNU General Public License (v3)"
required_apps = ["frappe/hrms", "frappe/erpnext"]
app_logo_url = "/assets/briskrew/images/mark.svg"
app_home = "/desk/briskrew-home"

add_to_apps_screen = [
	{
		"name": "briskrew",
		"logo": "/assets/briskrew/images/mark.svg",
		"title": "briskrew",
		"route": "/desk/briskrew-home",
		"setup_wizard_text": "Let's build a workplace your team will love.",
		"has_permission": "hrms.hr.utils.check_app_permission",
		"sequence_id": 2,
	},
]

# Includes in <head>
# ------------------

# Layer 1 theme: Cobalt & Lime design tokens + Espresso CSS variable mapping (pure CSS).
app_include_css = [
	"/assets/briskrew/css/briskrew-tokens.css",
	"/assets/briskrew/css/briskrew-desk.css",
]

# Website sign-in and password pages.
web_include_css = [
	"/assets/briskrew/css/briskrew-tokens.css",
	"/assets/briskrew/css/website.css",
]

website_context = {
	"favicon": "/assets/briskrew/images/mark.svg",
	"splash_image": "/assets/briskrew/images/mark.svg",
}

# Home Pages
# ----------

role_home_page = {
	"HR Manager": "desk/briskrew-home",
	"HR User": "desk/briskrew-home",
	"Leave Approver": "desk/briskrew-home",
	"Expense Approver": "desk/briskrew-home",
	"Employee": "desk/briskrew-home",
}

# Footer line on outgoing emails (see templates/emails/email_footer.html).
default_mail_footer = "Sent from briskrew"

# Legacy /flow redirects
# ----------------------

website_route_rules = [
	{"from_route": "/flow", "to_route": "flow_redirect"},
	{"from_route": "/flow/<path:app_path>", "to_route": "flow_redirect"},
]

# Installation
# ------------

after_install = "briskrew.install.after_install"

# Document Events
# ---------------

doc_events = {
	"Employee": {
		"validate": "briskrew.api.approvers.set_default_approvers",
	},
	"Leave Application": {
		"before_validate": "briskrew.api.approvers.set_request_approver",
	},
	"Expense Claim": {
		"before_validate": "briskrew.api.approvers.set_request_approver",
	},
	"Shift Request": {
		"before_validate": "briskrew.api.approvers.set_request_approver",
	},
}
