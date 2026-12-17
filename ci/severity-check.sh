#!/usr/bin/env bash
set -eu

# Run from the batch root before batch review.
shopt -s nullglob
stories=(stories/BUG-*.md stories/B-*.md)
[[ -n ${stories[0]:-} ]] || exit 0
status=0
for story in "${stories[@]}"; do
    awk '
        function problem(message) {
            print FILENAME ": " message
            failed = 1
        }
        /^Severity:/ { severity = $0; sub(/^Severity: /, "", severity); severities++ }
        /^Category:/ { category = $0; sub(/^Category: /, "", category); categories++ }
        /^Workaround: [^[:space:]]/ { workaround = 1 }
        END {
            if (severities != 1 || severity !~ /^(critical|high|medium|low)$/)
                problem("expected one Severity: critical|high|medium|low line")
            if (categories != 1 || category !~ /^(data|security|core-flow|deploy|prd|visual|test)$/)
                problem("expected one Category: data|security|core-flow|deploy|prd|visual|test line")
            if (!failed) {
                if (category ~ /^(data|security)$/ && severity != "critical")
                    problem(category " must be critical")
                if ((category == "deploy" || (category == "core-flow" && !workaround)) &&
                    severity !~ /^(critical|high)$/)
                    problem(category " must be at least high")
                if (category == "test" && severity !~ /^(medium|low)$/)
                    problem(category " must be at most medium")
                if (category == "visual" && severity == "critical")
                    problem(category " must be at most high")
            }
            exit failed
        }
    ' "$story" >&2 || status=1
done
exit "$status"
