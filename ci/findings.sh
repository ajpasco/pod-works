#!/usr/bin/env bash
set -eu

# ./run-role --findings: what is still open, with no model, for the orchestrator to paste unchanged
# before every approval question. It reads the backlog (stories/BUG-<n>.md and older stories/B-<n>.md),
# the rated entries of docs/mockup-findings.md and the newest report of each checker role in
# .pod/reports/, and prints exact counts by severity, one line for each critical and high item, and
# one line for every item when there are five or fewer. With more, the whole list goes on a page and
# its path prints last. While planning (no stories/STR-<n>.md yet) that page is a section of the
# screens page, .pod/screenshots/screens/index.html from the render check, replaced in place between
# marker comments on every run; otherwise it is .pod/screenshots/findings/index.html. The page runs no
# script and loads nothing; all text is escaped. No list is left on a page from an earlier run.
#
# The rules are explicit, so when in doubt it counts. A bug is open until its file has a `Status:` line
# saying fixed, resolved or closed. A rated finding is a line with `Severity: critical|high|medium|low`;
# its number is the one it starts with, else its place among the file's rated findings, and its title
# is the text before the severity, else the line above. A finding is on the bug list only when an open
# bug's `Source:` line names its file and number: `Source: <file>, finding <n>` (or `findings 2 and 4`,
# `findings 1-3`). A newest report whose verdict is `changes` but which rates no finding is named, so
# the founder reads it.

die() { printf "findings: %s\n" "$*" >&2; exit 2; }
# Byte-wise everywhere: macOS awk and sort stop at a byte that is not UTF-8 in other locales.
export LC_ALL=C
root=$(git rev-parse --show-toplevel 2>/dev/null) || die "run from a project worktree"
cd -- "$root" || die "cannot enter $root"
shopt -s nullglob

inputs=()
for bug in stories/BUG-*.md stories/B-*.md; do
    if [[ -f $bug ]]; then inputs+=("$bug"); fi
done
if [[ -f docs/mockup-findings.md ]]; then inputs+=(docs/mockup-findings.md); fi
# The newest report of each checker role that finished, with verdict pass or changes. A newer one that did
# not (verdict failed or blocked) is named for the founder to read, and the earlier one still counts. Story
# `review` reports stay out: review's findings are fixed in the batch or filed as bugs, so the bug files
# cover them.
unfinished=()
for role in prd-check design-check spec-check batch-review qa; do
    latest="" newer=""
    while IFS=$'\t' read -r _ report; do
        verdict=$(sed -n -E '/^---/q; s/^verdict:[[:space:]]*([A-Za-z]+).*/\1/p' "$report" | tr '[:upper:]' '[:lower:]')
        case $verdict in
            pass | changes) latest=$report; break ;;
            *) [[ -n $newer ]] || newer=$report ;;
        esac
    done < <(for report in .pod/reports/*-"$role"-*.md; do
        name=${report##*/}
        if [[ -f $report && $name =~ -$role-([0-9]{8}T[0-9]{6}Z)\.md$ ]]; then
            printf '%s\t%s\n' "${BASH_REMATCH[1]}$name" "$report"
        fi
    done | sort -r)
    if [[ -n $latest ]]; then inputs+=("$latest"); fi
    if [[ -n $newer ]]; then unfinished+=("$role" "$newer"); fi
done

work=$(mktemp -d) || die "cannot create a scratch folder"
trap 'rm -rf -- "$work"' EXIT

# One record per open item: sort key, severity, kind, id, title, category, source (never an empty
# field, so a tab-split read keeps them apart). And a READ record per report to read in full.
awk '
function trim(s) { sub(/^[[:space:]]+/, "", s); sub(/[[:space:]]+$/, "", s); return s }
function word(s) { return match(s, /^[a-z][a-z-]*/) ? substr(s, 1, RLENGTH) : "" }
function clean(t) {
    gsub(/\*\*|__/, "", t)
    gsub(/[[:space:]]+/, " ", t)
    t = trim(t)
    sub(/[[:space:]]*[-|:;,.(]+$/, "", t)
    return trim(t)
}
function short(t,    cut) {
    if (length(t) <= 140) return t
    cut = substr(t, 1, 140)
    if (cut !~ /[[:space:]]/) return t
    sub(/[[:space:]][^[:space:]]*$/, "", cut)
    return cut "..."
}
# The category a line gives, as "Category: prd" or a list item of it, or "".
function catof(t) {
    t = tolower(trim(t))
    sub(/^([-*+]|[0-9]+[.)])[[:space:]]+/, "", t)
    gsub(/[*_`]/, "", t)
    if (t !~ /^category:/) return ""
    sub(/^category:[[:space:]]*/, "", t)
    return word(t)
}
# The severity a line rates, or "". Sets at and len to where "Severity: <level>" sits.
function rated(low) {
    if (!match(low, /severity:[*_`[:space:]]*(critical|high|medium|low)/)) return ""
    if (substr(low, RSTART + RLENGTH, 1) ~ /[a-z0-9|\/]/) return ""
    at = RSTART; len = RLENGTH
    level = substr(low, RSTART, RLENGTH)
    sub(/^.*[^a-z]/, "", level)
    return level
}
function add(sev, kind, id, title, cat, source, num,    r) {
    if (!(sev in RANK)) sev = "unrated"
    r = RANK[sev]
    title = short(clean(title))
    if (title == "") title = "no title given"
    if (cat == "") cat = "not given"
    printf "%d.%d.%s.%08d\t%s\t%s\t%s\t%s\t%s\t%s\n", r, (kind == "bug" ? 0 : 1), (kind == "bug" ? "" : source), \
        num + 0, sev, kind, id, title, cat, source
}
# An open bug'"'"'s Source: line files the findings it names by number: "<file>, finding 2",
# "findings 2 and 4" or "findings 1-3". A file named with no number files nothing.
function link_source(s,    n, t, i, w, doc, listing, a, b, k) {
    gsub(/–|—/, "-", s)
    gsub(/[`*()"]/, " ", s)
    n = split(s, t, /[[:space:],;]+/)
    doc = ""; listing = 0
    for (i = 1; i <= n; i++) {
        w = tolower(t[i])
        if (w == "") continue
        if (w ~ /\.md([^a-z0-9]|$)/) {
            doc = t[i]
            sub(/\.md.*$/, ".md", doc)
            sub(/^.*\//, "", doc)
            listing = 0
        } else if (w ~ /^findings?$/) {
            listing = 1
        } else if (listing && doc != "" && w ~ /^[0-9]+(-[0-9]+)?[.:]?$/) {
            sub(/[.:]$/, "", w)
            a = w; b = w
            if (index(w, "-")) { a = substr(w, 1, index(w, "-") - 1); b = substr(w, index(w, "-") + 1) }
            for (k = a + 0; k <= b + 0 && k <= a + 200; k++) link[doc, k] = 1
        } else if (!(listing && w ~ /^(and|to|&)$/)) {
            listing = 0
        }
    }
}
function read_bug(f,    i, line, low, id, num, title, sev, s, cat, done, nsrc, src) {
    id = f; sub(/^.*\//, "", id); sub(/\.md$/, "", id)
    num = id; sub(/^(BUG|B)-/, "", num)
    title = ""; sev = ""; cat = ""; done = 0; nsrc = 0
    for (i = 1; i <= lines[f]; i++) {
        line = text[f, i]; low = tolower(line)
        if (title == "" && line ~ /^#+[[:space:]]/) {
            title = line
            sub(/^#+[[:space:]]*/, "", title)
            if (index(title, id) == 1) {
                title = substr(title, length(id) + 1)
                sub(/^[[:space:]]*(:|–|—|-|\.)?[[:space:]]*/, "", title)
            }
        }
        if (low ~ /^severity:/) {
            s = low; sub(/^severity:[*_`[:space:]]*/, "", s); s = word(s)
            if (s in RANK && s != "unrated" && (sev == "" || RANK[s] < RANK[sev])) sev = s
        }
        if (cat == "" && low ~ /^category:/) { cat = low; sub(/^category:[*_`[:space:]]*/, "", cat); cat = word(cat) }
        if (low ~ /^status:[*_`[:space:]]*(fixed|resolved|closed)/) done = 1
        if (low ~ /^source:/) src[++nsrc] = substr(line, 8)
    }
    if (done) return
    for (i = 1; i <= nsrc; i++) link_source(src[i])
    add(sev, "bug", id, title, cat, f, num ~ /^[0-9]+$/ ? num : 0)
}
function read_findings(f,    doc, start, verdict, i, line, low, sev, sat, slen, nf, pre, post, num, title, np, cell, \
        nq, after, d, w, k, t, tl, cat, deflt) {
    doc = f; sub(/^.*\//, "", doc)
    start = 1; verdict = ""
    if (f != "docs/mockup-findings.md") {
        for (i = 1; i <= lines[f]; i++) {
            if (verdict == "" && text[f, i] ~ /^verdict:/) {
                verdict = tolower(text[f, i]); sub(/^verdict:[[:space:]]*/, "", verdict); verdict = word(verdict)
            }
            if (text[f, i] ~ /^---[[:space:]]*$/) { start = i + 1; break }
        }
    }
    deflt = ""
    for (i = start; i <= lines[f] && deflt == ""; i++)
        if (rated(tolower(text[f, i])) == "") deflt = catof(text[f, i])
    nf = 0
    for (i = start; i <= lines[f]; i++) {
        line = text[f, i]; low = tolower(line)
        sev = rated(low)
        if (sev == "") continue
        sat = at; slen = len
        nf++
        pre = substr(line, 1, sat - 1); post = substr(line, sat + slen)
        num = ""
        if (match(pre, /^[[:space:]]*[0-9]+[.)][[:space:]]/)) {
            num = substr(pre, 1, RLENGTH); gsub(/[^0-9]/, "", num); pre = substr(pre, RLENGTH + 1)
        }
        sub(/^[[:space:]]*([-*+]|#+)[[:space:]]+/, "", pre)
        if (index(pre, "|")) {
            # A row: <section> | <width> | <screenshot> | check <n> | Severity: ... | sure | <what a user notices>
            np = split(pre, cell, "|")
            title = trim(cell[1]); w = trim(cell[2])
            if (w ~ /^[0-9]+([[:space:]]*px)?$/) title = title ", " w
            nq = split(post, after, "|"); d = ""
            for (k = nq; k >= 1 && d == ""; k--) d = trim(after[k])
            if (d != "" && tolower(d) !~ /^(sure|unsure)$/) title = title ": " d
        } else {
            title = clean(pre)
            # Severity on a line of its own: the title is the nearest line above, past blank and key lines.
            for (k = i - 1; title == "" && k >= start && k > i - 8; k--) {
                t = trim(text[f, k]); tl = tolower(t)
                if (t == "") continue
                if (rated(tl) != "") break
                if (tl ~ /^([-*+][[:space:]]+)?[*_]*(category|workaround|status|source|where|severity)[*_]*:/) continue
                if (match(t, /^[0-9]+[.)][[:space:]]/)) {
                    if (num == "") { num = substr(t, 1, RLENGTH); gsub(/[^0-9]/, "", num) }
                    t = substr(t, RLENGTH + 1)
                }
                sub(/^([-*+]|#+)[[:space:]]+/, "", t)
                title = clean(t)
                if (title == "") title = "no title given"
            }
        }
        if (num == "") num = nf
        cat = ""
        if (match(substr(low, sat + slen), /category:[*_`[:space:]]*[a-z][a-z-]*/)) {
            cat = substr(substr(low, sat + slen), RSTART, RLENGTH); sub(/^category:[*_`[:space:]]*/, "", cat)
        }
        for (k = i + 1; cat == "" && k <= lines[f] && k <= i + 6; k++) {
            if (trim(text[f, k]) == "" || rated(tolower(text[f, k])) != "") break
            cat = catof(text[f, k])
        }
        for (k = i - 1; cat == "" && k >= start && k >= i - 6; k--) {
            if (trim(text[f, k]) == "" || rated(tolower(text[f, k])) != "") break
            cat = catof(text[f, k])
        }
        if (cat == "") cat = deflt
        if (!((doc, num) in link)) add(sev, "finding", "finding " num, title, cat, f, num)
    }
    if (verdict == "changes" && nf == 0) print "READ\t" f
}
BEGIN {
    # Listing order: an unknown severity could be serious, so it comes straight after high.
    RANK["critical"] = 1; RANK["high"] = 2; RANK["unrated"] = 3; RANK["medium"] = 4; RANK["low"] = 5
    for (a = 1; a < ARGC; a++) {
        f = ARGV[a]
        if (f != "/dev/null") { order[++nfiles] = f; lines[f] = 0 }
    }
}
{ sub(/\r$/, ""); lines[FILENAME] = FNR; text[FILENAME, FNR] = $0 }
END {
    # Bugs first: each open bug says which findings are already on the bug list.
    for (a = 1; a <= nfiles; a++) if (order[a] ~ /^stories\//) read_bug(order[a])
    for (a = 1; a <= nfiles; a++) if (order[a] !~ /^stories\//) read_findings(order[a])
}
' ${inputs[@]+"${inputs[@]}"} /dev/null >"$work/raw"

grep '^READ	' "$work/raw" | cut -f 2 >"$work/read" || :
grep -v '^READ	' "$work/raw" | sort >"$work/items" || :

critical=0 high=0 medium=0 low=0 unrated=0 filed=0 total=0
while IFS=$'\t' read -r _ sev kind _; do
    total=$((total + 1))
    case $sev in
        critical) critical=$((critical + 1)) ;;
        high) high=$((high + 1)) ;;
        medium) medium=$((medium + 1)) ;;
        low) low=$((low + 1)) ;;
        *) unrated=$((unrated + 1)) ;;
    esac
    [[ $kind != bug ]] || filed=$((filed + 1))
done <"$work/items"
reads=0
while IFS= read -r _; do reads=$((reads + 1)); done <"$work/read"

counts=""
for pair in "critical $critical" "high $high" "medium $medium" "low $low" "unrated $unrated"; do
    [[ ${pair#* } == 0 ]] || counts="${counts:+$counts, }${pair#* } ${pair%% *}"
done
unfiled=$((total - filed))
not_filed="not filed as bugs yet"
((unfiled != 1)) || not_filed="not filed as a bug yet"
if ((total == 0)); then
    if ((reads || ${#unfinished[@]})); then summary="Nothing rated is open."; else summary="Nothing open."; fi
elif ((unfiled == 0)); then
    summary="Still open: $counts (all on the bug list)."
elif ((filed == 0)); then
    summary="Still open: $counts ($not_filed)."
else
    summary="Still open: $counts ($filed on the bug list; $unfiled $not_filed)."
fi

# One plain line per item: "Medium: BUG-5, <title> (stories/BUG-5.md)" or "Low: <title> (<file>, finding 2)".
item_line() {
    local label
    case $1 in
        critical) label=Critical ;;
        high) label=High ;;
        medium) label=Medium ;;
        low) label=Low ;;
        *) label=Unrated ;;
    esac
    if [[ $2 == bug ]]; then printf "%s: %s, %s (%s)\n" "$label" "$3" "$4" "$5"
    else printf "%s: %s (%s, %s)\n" "$label" "$4" "$5" "$3"
    fi
}
# Print the items whose seriousness is $1: all, serious (critical, high, unrated) or rest.
print_items() {
    local sev kind id title source
    while IFS=$'\t' read -r _ sev kind id title _ source; do
        case $1:$sev in
            all:* | serious:critical | serious:high | serious:unrated | rest:medium | rest:low)
                item_line "$sev" "$kind" "$id" "$title" "$source" ;;
        esac
    done <"$work/items"
}

printf "%s\n" "$summary"
if ((total <= 5)); then print_items all; else print_items serious; fi
if ((reads)); then
    if ((reads == 1)); then
        printf "A check asked for changes but rated no finding, so it is not counted above. Read it:\n"
    else
        printf "%s checks asked for changes but rated no finding, so they are not counted above. Read each:\n" "$reads"
    fi
    while IFS= read -r report; do printf "%s/%s\n" "$root" "$report"; done <"$work/read"
fi
set -- ${unfinished[@]+"${unfinished[@]}"}
while (($#)); do
    printf "The newest %s did not finish, so it is not counted above. Read it:\n%s/%s\n" "$1" "$root" "$2"
    shift 2
done

# The page: above five items only. Never through a link, and never one left from an earlier run.
screens=.pod/screenshots/screens/index.html
alone=.pod/screenshots/findings/index.html
start_mark="<!-- pod-works open findings: start -->"
end_mark="<!-- pod-works open findings: end -->"
no_links() {
    local path
    for path in "$@"; do [[ ! -L $path ]] || return 1; done
}
# Replace page $1 with what the command after it prints, through a new temporary file in the page's
# folder, which the caller has checked: a link planted at any name there is never written through, and
# the page is left as it was if the command fails.
replace() {
    local page=$1 temp
    shift
    temp=$(mktemp "${page%/*}/.findings.XXXXXX") || return 1
    if "$@" >"$temp" && chmod 644 "$temp" && mv -f "$temp" "$page"; then return 0; fi
    rm -f -- "$temp"
    return 1
}
# Print page $1 without any findings section, with section file $2 (if any) after the page's
# navigation, else its header, else before </body>, else at the end. A start marker with no end marker
# after it is dropped alone. Lines may end in CR LF.
# shellcheck disable=SC2329 # run through replace
without_section() {
    awk -v start="$start_mark" -v end="$end_mark" -v section="${2:-}" '
        function bare(s) { sub(/\r$/, "", s); return s }
        function put() { if (section != "" && !done) { while ((getline l < section) > 0) print l; close(section); done = 1 } }
        NR == FNR {
            l = bare($0)
            if (l == end) last_end = FNR
            if (l ~ /<\/nav>/ && !nav) nav = FNR
            if (l ~ /<\/header>/ && !header) header = FNR
            if (l ~ /<\/body>/ && !body) body = FNR
            next
        }
        FNR == 1 { if (nav) anchor = "nav"; else if (header) anchor = "header"; else if (body) anchor = "body" }
        { l = bare($0) }
        skip { if (l == end) skip = 0; next }
        l == start { if (FNR < last_end) skip = 1; next }
        l == end { next }
        anchor == "body" && l ~ /<\/body>/ { put() }
        { print }
        anchor == "nav" && l ~ /<\/nav>/ { put() }
        anchor == "header" && l ~ /<\/header>/ { put() }
        END { put() }
    ' "$1" "$1"
}
section() {
    awk -F '\t' -v summary="$summary" -v start="$start_mark" -v end="$end_mark" -v reads="$work/read" '
        function esc(s) {
            gsub(/&/, "\\&amp;", s); gsub(/</, "\\&lt;", s); gsub(/>/, "\\&gt;", s)
            gsub(/"/, "\\&quot;", s); gsub(/'"'"'/, "\\&#39;", s); gsub(/:\/\//, "\\&#58;//", s)
            return s
        }
        BEGIN {
            LABEL["critical"] = "Critical"; LABEL["high"] = "High"; LABEL["medium"] = "Medium"; LABEL["low"] = "Low"
            LABEL["unrated"] = "Unrated"
            print start
            print "<section id=\"open-findings\" aria-labelledby=\"open-findings-title\">"
            print "<style>"
            print "#open-findings{max-width:1240px;margin:0 auto;padding:28px 16px 8px}"
            print "#open-findings h2{font-size:28px;line-height:1.15;margin:0 0 8px}"
            print "#open-findings p{margin:0 0 12px;max-width:44em}"
            print "#open-findings .wrap{overflow-x:auto;background:#fff;border:1px solid #d1d1d6;border-radius:10px}"
            print "#open-findings table{width:100%;border-collapse:collapse;font-size:15px;line-height:1.4}"
            print "#open-findings th,#open-findings td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid #e5e5ea}"
            print "#open-findings th{background:#e9e9ed;font-weight:600}"
            print "#open-findings tr:last-child td{border-bottom:0}"
            print "#open-findings .sev,#open-findings .id{font-weight:600;white-space:nowrap}"
            print "#open-findings .serious{color:#b3261e}"
            print "#open-findings .src{color:#6c6c70;overflow-wrap:anywhere}"
            print "@media (max-width:640px){#open-findings thead{display:none}"
            print "#open-findings table,#open-findings tbody,#open-findings tr,#open-findings td{display:block}"
            print "#open-findings tr{padding:10px 12px;border-bottom:1px solid #e5e5ea}"
            print "#open-findings td{padding:0;border:0}"
            print "#open-findings td.sev,#open-findings td.id,#open-findings td.cat,#open-findings td.src{display:inline;margin-right:8px}"
            print "#open-findings td.cat{color:#6c6c70}}"
            print "</style>"
            print "<h2 id=\"open-findings-title\">Bugs and findings still open</h2>"
            print "<p>" esc(summary) "</p>"
            print "<p>Every bug on the bug list not marked fixed, and every rated finding in docs/mockup-findings.md and the newest check reports that no open bug names, most serious first.</p>"
            print "<div class=\"wrap\"><table>"
            print "<thead><tr><th scope=\"col\">Severity</th><th scope=\"col\">ID</th><th scope=\"col\">What</th><th scope=\"col\">Category</th><th scope=\"col\">Written in</th></tr></thead>"
            print "<tbody>"
        }
        {
            cls = ($2 == "critical" || $2 == "high" || $2 == "unrated") ? "sev serious" : "sev"
            printf "<tr><td class=\"%s\">%s</td><td class=\"id\">%s</td><td>%s</td><td class=\"cat\">%s</td><td class=\"src\">%s</td></tr>\n", \
                cls, LABEL[$2], esc($4), esc($5), esc($6), esc($7)
        }
        END {
            print "</tbody>"
            print "</table></div>"
            n = 0
            while ((getline line < reads) > 0) {
                if (!n++) print "<p>A check asked for changes but rated no finding, so it is not counted above. Read:</p>\n<ul>"
                print "<li class=\"src\">" esc(line) "</li>"
            }
            if (n) print "</ul>"
            print "</section>"
            print end
        }
    ' "$work/items"
}
# The page of its own: the same section in a plain document.
# shellcheck disable=SC2329 # run through replace
standalone() {
    printf '%s\n' '<!DOCTYPE html>' '<html lang="en">' '<head>' '<meta charset="utf-8">' \
        '<meta name="viewport" content="width=device-width, initial-scale=1">' '<title>Still open</title>' \
        '<style>:root{color-scheme:light}body{margin:0;background:#f2f2f7;color:#1c1c1e;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}</style>' \
        '</head>' '<body>'
    section
    printf '%s\n' '</body>' '</html>'
}

screens_ok=0
if no_links .pod .pod/screenshots .pod/screenshots/screens "$screens" && [[ -f $screens ]]; then screens_ok=1; fi
alone_ok=0
if no_links .pod .pod/screenshots .pod/screenshots/findings "$alone"; then alone_ok=1; fi
# Planning lasts until the stories stop writes stories/STR-<n>.md: the PRD and tier stops.
stories=(stories/STR-*.md)
planning=1
((${#stories[@]} == 0)) || planning=0
page="" trouble=""
if ((total > 5)); then
    if ((planning && screens_ok)); then
        if section >"$work/section" && replace "$screens" without_section "$screens" "$work/section"; then
            page=$screens
        else
            trouble="$screens could not be changed"
        fi
    elif ((!alone_ok)); then
        trouble="$alone would be written through a link"
    elif mkdir -p .pod/screenshots/findings && replace "$alone" standalone; then
        page=$alone
    else
        trouble="$alone could not be written"
    fi
fi
if ((screens_ok)) && [[ $page != "$screens" ]] && grep -qF -- "$start_mark" "$screens"; then
    replace "$screens" without_section "$screens" || :
fi
if ((alone_ok)) && [[ $page != "$alone" ]]; then rm -f -- "$alone"; fi

if [[ -n $page ]]; then
    printf "The full list is on this page:\n%s/%s\n" "$root" "$page"
elif [[ -n $trouble ]]; then
    printf "No page for the full list (%s), so here is the rest:\n" "$trouble"
    print_items rest
fi
exit 0
