# agent-plugins-builder dogfoods its own template: every recipe comes from the template justfile,
# only the paths below differ. Edit recipes in the template, not here.
set allow-duplicate-variables := true

import "plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/justfile"

scripts := "plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/scripts"
schema := "plugins/agent-plugins-builder/skills/scaffold-plugin-marketplace/template/schemas/agent-plugin-with-extensions.schema.json"
