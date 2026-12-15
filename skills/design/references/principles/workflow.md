# Principles

Route a UI decision to the design principle that governs it. The names are standard design vocabulary and are not explained here; apply the one that matches the situation. When a project has its own design skill or guidelines, they override the textbook. The Note column records where Duc's own preference differs.

| When you are… | Apply | Note |
| --- | --- | --- |
| Placing a control, page or menu; choosing a layout | Jakob's Law | Compare against mainstream apps the user already knows. |
| Reviewing a screen that feels busy, flat or unfocused | Visual hierarchy; Gestalt similarity and proximity | |
| Showing a list of settings or items with editable values | Progressive disclosure (summary first, edit on demand) | |
| Deciding how many controls or options a surface keeps | Hick's Law | Remove what isn't needed before hiding it; no "Advanced" bin. |
| Placing a direct action (Edit, Retry, Add) | Fitts's Law | |
| Changing a tab, panel or dialog's content | Layout stability (no layout shift) | |
| Anything that changes, fails or falls back | Visibility of system status (Nielsen 1) | No silent fallbacks. |
| Writing a label, button, title or menu item | Match between system and real world (Nielsen 2) | Name the job, not the object. |
| An action that loosens safety, deletes or can't be undone | Error prevention (Nielsen 5) | Tightening needs no confirmation. |
| Asking for input the user may not remember (paths, hosts, ids) | Recognition rather than recall (Nielsen 6) | Offer a list; keep typing as a fallback. |
| Picking a control's shape (chevron, breadcrumb, menu, dialog) | Signifiers (Norman) | |
| One choice or action that appears on more than one surface or tab | Consistency and standards (Nielsen 4) | |
| Adding an entry point, or a feature that takes over an existing job | Principle of least surprise; one control per job | Count the existing doors to the same destination first. |
| Deciding what a pick changes (a record, a default, a draft) | Principle of least surprise | |

A situation can match several rows; apply each. Say which principle a finding violates when you report it.
