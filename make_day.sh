#!/bin/bash

YEAR=2026
DAY=$(printf %d $1)
ZERO_DAY=$(printf %02d $1)
TEMPLATE=${2:-"python"}

mkdir ${ZERO_DAY}

curl -b "session=${AOC_SESSION}" -o ${ZERO_DAY}/input.txt https://adventofcode.com/${YEAR}/day/${DAY}/input

tail -n 3 ${ZERO_DAY}/input.txt

if ! ls -d -- "$ZERO_DAY"/main.* >/dev/null 2>&1;
then
	case "$TEMPLATE" in
		"go")
			cp templates/main.go ${ZERO_DAY}/main.go
			;;
		"python")
			cp templates/main.py ${ZERO_DAY}/main.py
			;;
		"rust")
			cp templates/main.rs ${ZERO_DAY}/
			cat >> Cargo.toml <<-EOF

				[[bin]]
				name = "day${ZERO_DAY}"
				path = "${ZERO_DAY}/main.rs"
			EOF
			;;
		*)
			echo "Unknown template '${TEMPLATE}'"
	esac
fi

touch ${ZERO_DAY}/sample.txt
