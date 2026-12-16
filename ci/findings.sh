#!/usr/bin/env bash
set -eu

# ./run-role --findings: what is still open, with no model, for the orchestrator to paste unchanged
# before every approval question. It reads the backlog (stories/BUG-<n>.md and older stories/B-<n>.md),
# the rated entries of docs/mockup-findings.md and the newest report of each checker role in
# .pod/reports/, and prints exact counts by severity, one line for each critical and high item, and
# one line for every item when there are five or fewer. With more, the whole list goes on a page and
# its path prints last: a section of the screens page (.pod/screenshots/screens/index.html, from the
# render check) when there is one, replaced in place between marker comments on every run, else
# .pod/screenshots/findings/index.html. The page runs no script and loads nothing; all text is
# escaped. With five or fewer items, no list page is left behind.
#
# Fixed bugs are left out: a bug whose `Tests: BUG-<n>` commit (the fix role's) is in this branch's
# history, which means its fix merged, or whose file has a `Status:` line saying fixed, resolved or
# closed. A rated finding is a line with `Severity: critical|high|medium|low`; its title is the text
# before that on the line, else the line above. A finding already filed as a bug is left out: a bug's
# `Source:` line names its file with its number (`finding <n>`, or the item's place in the file), or
# names the file alone and has the finding's severity; or an earlier report of the same role and story
# had a filed finding in the same words, as a recheck repeats it. A newest report whose verdict is
# `changes` but which rates no finding is named, so the founder reads it. It never shows fewer than it
# found: what it cannot match to a bug, it counts.

die() { printf "findings: %s\n" "$*" >&2; exit 2; }
# Byte-wise everywhere: macOS awk and sort stop at a byte that is not UTF-8 in other locales.
export LC_ALL=C
root=$(git rev-parse --show-toplevel 2>/dev/null) || die "run from a project worktree"
cd -- "$root" || die "cannot enter $root"
shopt -s nullglob

# Bugs whose fix merged into this branch: the fix role commits a bug's tests with `Tests: BUG-<n>`.
fixed=" "
if git rev-parse --verify -q HEAD >/dev/null 2>&1; then
    fixed=" $(git log -E --grep='^Tests: (BUG|B)-[0-9]+' --format=%B HEAD 2>/dev/null |
        sed -n -E 's/^Tests: (BUG|B)-([0-9]+)[[:space:]]*$/\2/p' | sort -u | tr '\n' ' ')"
fi

inputs=()
for bug in stories/BUG-*.md stories/B-*.md; do
    if [[ -f $bug ]]; then inputs+=("$bug"); fi
done
if [[ -f docs/mockup-findings.md ]]; then inputs+=(docs/mockup-findings.md); fi
# The newest report of each checker role, after every earlier report of the same role and story, oldest
# first, so a recheck that repeats a filed finding can be matched to it.
newest=" "
for role in prd-check design-check spec-check batch-review qa; do
    latest="" latest_stamp="" story=""
    for report in .pod/reports/*-"$role"-*.md; do
        name=${report##*/}
        [[ -f $report && $name =~ ^(.+)-$role-([0-9]{8}T[0-9]{6}Z)\.md$ ]] || continue
        if [[ -z $latest || ${BASH_REMATCH[2]} > $latest_stamp ||
            (${BASH_REMATCH[2]} == "$latest_stamp" && $name > ${latest##*/}) ]]; then
            latest=$report latest_stamp=${BASH_REMATCH[2]} story=${BASH_REMATCH[1]}
        fi
    done
    [[ -n $latest ]] || continue
    newest="$newest$latest "
    for report in .pod/reports/"$story"-"$role"-*.md; do
        name=${report##*/}
        [[ -f $report && $name =~ ^(.+)-$role-([0-9]{8}T[0-9]{6}Z)\.md$ && ${BASH_REMATCH[1]} == "$story" ]] || continue
        [[ $report == "$latest" ]] || inputs+=("$report")
    done
    inputs+=("$latest")
done

work=$(mktemp -d) || die "cannot create a scratch folder"
trap 'rm -rf -- "$work"' EXIT

# One record per open item: sort key, severity, kind, id, title, category, source (never an empty
# field, so a tab-split read keeps them apart). And a READ record per report to read in full.
awk -v fixed="$fixed" -v newest="$newest" '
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
function keyof(t) {
    t = tolower(t)
    gsub(/[`*_]/, "", t)
    gsub(/[[:space:]]+/, " ", t)
    return clean(t)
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
# A bug'"'"'s Source: line: each file it names, with the finding numbers that follow "finding(s)", or none.
function link_source(s, sev,    n, t, i, w, doc, got, mode, a, b, k) {
    gsub(/–|—/, "-", s)
    gsub(/[`*()"]/, " ", s)
    n = split(s, t, /[[:space:],;]+/)
    doc = ""; got = 0; mode = 0
    for (i = 1; i <= n; i++) {
        w = tolower(t[i])
        if (w == "") continue
        if (w ~ /\.md([^a-z0-9]|$)/) {
            if (doc != "" && !got) linkall[doc, sev] = 1
            doc = t[i]
            sub(/\.md.*$/, ".md", doc)
            sub(/^.*\//, "", doc)
            sub(/^[^A-Za-z0-9]+/, "", doc)
            got = 0; mode = 0
            continue
        }
        if (w ~ /^(finding|findings|item|items)$/) { mode = 1; continue }
        if (w ~ /^#[0-9]/) { sub(/^#/, "", w); mode = 1 }
        if (mode && doc != "" && w ~ /^[0-9]+(-[0-9]+)?[.:]?$/) {
            sub(/[.:]$/, "", w)
            a = w; b = w
            if (index(w, "-")) { a = substr(w, 1, index(w, "-") - 1); b = substr(w, index(w, "-") + 1) }
            for (k = a + 0; k <= b + 0 && k <= a + 200; k++) link[doc, k] = 1
            got = 1
            continue
        }
        if (mode && w ~ /^(and|to|&)$/) continue
        mode = 0
    }
    if (doc != "" && !got) linkall[doc, sev] = 1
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
    if (num ~ /^[0-9]+$/ && index(fixed, " " (num + 0) " ")) done = 1
    for (i = 1; i <= nsrc; i++) link_source(src[i], sev == "" ? "unrated" : sev)
    if (!done) add(sev, "bug", id, title, cat, f, num ~ /^[0-9]+$/ ? num : 0)
}
function read_findings(f,    doc, name, r, k, rs, start, verdict, i, line, low, sev, sat, slen, nf, pre, post, \
        num, title, keytext, np, cell, nq, after, d, w, t, tl, cat, deflt, filed, key) {
    doc = f; sub(/^.*\//, "", doc)
    start = 1; verdict = ""; rs = ""
    if (kind[f] == "report") {
        for (i = 1; i <= lines[f]; i++) {
            if (verdict == "" && text[f, i] ~ /^verdict:/) {
                verdict = tolower(text[f, i]); sub(/^verdict:[[:space:]]*/, "", verdict); verdict = word(verdict)
            }
            if (text[f, i] ~ /^---[[:space:]]*$/) { start = i + 1; break }
        }
        name = doc; sub(/-[0-9]+T[0-9]+Z\.md$/, "", name)
        for (k = 1; k <= nroles; k++) {
            r = roles[k]
            if (length(name) > length(r) + 1 && substr(name, length(name) - length(r)) == "-" r)
                rs = r "|" substr(name, 1, length(name) - length(r) - 1)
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
            keytext = pre
        } else {
            title = clean(pre)
            if (title == "") {
                # Severity on a line of its own: the title is the nearest line above, past blank and key lines.
                for (k = i - 1; k >= start && k > i - 8; k--) {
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
                    break
                }
            }
            keytext = title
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
        filed = ((doc, num) in link) || ((doc, sev) in linkall)
        key = sev "|" keyof(keytext)
        if (!filed && rs != "" && keytext != "" && ((rs, key) in filedkey)) filed = 1
        if (filed && rs != "" && keytext != "") filedkey[rs, key] = 1
        if (!filed && (kind[f] == "notes" || index(newest, " " f " ")))
            add(sev, "finding", "finding " num, title, cat, f, num)
    }
    if (kind[f] == "report" && index(newest, " " f " ") && verdict == "changes" && nf == 0) print "READ\t" f
}
BEGIN {
    # Listing order: an unknown severity could be serious, so it comes straight after high.
    RANK["critical"] = 1; RANK["high"] = 2; RANK["unrated"] = 3; RANK["medium"] = 4; RANK["low"] = 5
    nroles = split("prd-check design-check spec-check batch-review qa", roles, " ")
    for (a = 1; a < ARGC; a++) {
        f = ARGV[a]
        if (f == "/dev/null") continue
        order[++nfiles] = f
        kind[f] = (f ~ /^stories\//) ? "bug" : (f == "docs/mockup-findings.md") ? "notes" : "report"
        lines[f] = 0
    }
}
{ sub(/\r$/, ""); lines[FILENAME] = FNR; text[FILENAME, FNR] = $0 }
END {
    # Bugs first: every bug, fixed or open, says which findings are already filed.
    for (a = 1; a <= nfiles; a++) if (kind[order[a]] == "bug") read_bug(order[a])
    for (a = 1; a <= nfiles; a++) if (kind[order[a]] != "bug") read_findings(order[a])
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
if ((total == 0)); then
    if ((reads)); then summary="Nothing rated is open."; else summary="Nothing open."; fi
elif ((unfiled == 0)); then
    summary="Still open: $counts (in the backlog)."
elif ((filed == 0)); then
    if ((unfiled == 1)); then summary="Still open: $counts (no bug names it)."; else summary="Still open: $counts (no bug names them)."; fi
else
    summary="Still open: $counts ($filed in the backlog; no bug names the other $unfiled)."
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
# shellcheck disable=SC2329 # called through print_items' argument
serious() { [[ $1 == critical || $1 == high || $1 == unrated ]]; }
# shellcheck disable=SC2329 # called through print_items' argument
any() { :; }
print_items() {
    local sev kind id title source
    while IFS=$'\t' read -r _ sev kind id title _ source; do
        if "$1" "$sev"; then item_line "$sev" "$kind" "$id" "$title" "$source"; fi
    done <"$work/items"
}
# shellcheck disable=SC2329 # called through print_items' argument
not_serious() { ! serious "$1"; }

printf "%s\n" "$summary"
if ((total <= 5)); then print_items any; else print_items serious; fi
if ((reads)); then
    if ((reads == 1)); then
        printf "A check asked for changes but rated no finding, so it is not counted above. Read it:\n"
    else
        printf "%s checks asked for changes but rated no finding, so they are not counted above. Read each:\n" "$reads"
    fi
    while IFS= read -r report; do printf "%s/%s\n" "$root" "$report"; done <"$work/read"
fi

# The page: above five items only. Never through a link, and never one left from an earlier run.
screens=.pod/screenshots/screens/index.html
alone=.pod/screenshots/findings/index.html
start_mark="<!-- pod-works open findings: start -->"
end_mark="<!-- pod-works open findings: end -->"
no_links() {
    local path
    for path in "$@"; do [[ ! -L $path ]] || return 1; done
}
# Copy a page without its findings section, adding the new one (if any) after the page's navigation,
# else its header, else before </body>, else at the end.
place() {
    local page=$1 section=$2 anchor=end
    if [[ -n $section ]]; then
        if grep -q '</nav>' "$page"; then anchor=nav
        elif grep -q '</header>' "$page"; then anchor=header
        elif grep -q '</body>' "$page"; then anchor=body
        fi
    fi
    local paired=0
    if grep -qxF -- "$start_mark" "$page" && grep -qxF -- "$end_mark" "$page"; then paired=1; fi
    awk -v start="$start_mark" -v end="$end_mark" -v section="$section" -v anchor="$anchor" -v paired="$paired" '
        function put() { if (section != "" && !done) { while ((getline l < section) > 0) print l; close(section); done = 1 } }
        $0 == start { if (paired) skip = 1; next }
        skip { if ($0 == end) skip = 0; next }
        $0 == end { next }
        anchor == "body" && /<\/body>/ { put() }
        { print }
        anchor == "nav" && /<\/nav>/ { put() }
        anchor == "header" && /<\/header>/ { put() }
        END { put() }
    ' "$page" >"$page.findings.part" && mv -f "$page.findings.part" "$page"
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
            print "<p>Every bug in the backlog that is not fixed, and every rated finding in docs/mockup-findings.md and the newest check reports that no bug names, most serious first.</p>"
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
# The page of its own, where there is no screens page: the same section in a plain document.
standalone() {
    printf '%s\n' '<!DOCTYPE html>' '<html lang="en">' '<head>' '<meta charset="utf-8">' \
        '<meta name="viewport" content="width=device-width, initial-scale=1">' '<title>Still open</title>' \
        '<style>:root{color-scheme:light}body{margin:0;background:#f2f2f7;color:#1c1c1e;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}</style>' \
        '</head>' '<body>'
    section
    printf '%s\n' '</body>' '</html>'
}
page="" trouble=""
if no_links .pod .pod/screenshots .pod/screenshots/screens "$screens" && [[ -f $screens ]]; then
    if ((total > 5)); then
        section >"$work/section" && place "$screens" "$work/section" && page=$screens || trouble="the screens page could not be changed"
    elif grep -qF -- "$start_mark" "$screens"; then
        place "$screens" "" || :
    fi
elif [[ -e $screens || -L $screens ]] && ((total > 5)); then
    trouble="$screens is not a plain file inside the project"
fi
if no_links .pod .pod/screenshots .pod/screenshots/findings "$alone"; then
    if [[ -n $page || $total -le 5 || -n $trouble ]]; then
        rm -f -- "$alone"
    elif mkdir -p .pod/screenshots/findings && standalone >"$alone.part" && mv -f "$alone.part" "$alone"; then
        page=$alone
    else
        rm -f -- "$alone.part"
        trouble="$alone could not be written"
    fi
elif [[ -z $page ]] && ((total > 5)); then
    trouble="$alone would be written through a link"
fi
if [[ -n $page ]]; then
    printf "The full list is on this page:\n%s/%s\n" "$root" "$page"
elif [[ -n $trouble ]]; then
    printf "No page for the full list (%s), so here is the rest:\n" "$trouble"
    print_items not_serious
fi
exit 0
