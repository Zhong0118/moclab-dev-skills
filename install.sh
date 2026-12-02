#!/bin/sh
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ "$#" -gt 0 ]; then
  set -- --agent "$@"
fi

# The GitHub tree URLs select the same upstream revisions as the comparison.
install_pack() {
  source_url=$1
  shift
  npx --yes skills@1.10.0 add "$source_url" --global --yes "$@"
}

install_pack https://github.com/oil-oil/oil-dev-skills/tree/20b8f827f79a710e6fee6b4fe240673e3d01da66 "$@" --skill \
  oil-explore oil-research oil-plan oil-delegate oil-code-review oil-bug-fix oil-govern
install_pack https://github.com/mattpocock/skills/tree/fe3b143d813e0d9f0b22531e4e4c5f239745d643 "$@" --skill \
  improve-codebase-architecture codebase-design domain-modeling grilling
install_pack https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7 "$@" --skill \
  systematic-debugging test-driven-development verification-before-completion
install_pack "$root" "$@" --skill moclab-dev
