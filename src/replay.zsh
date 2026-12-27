source "$1"
while IFS= read -r q; do
  reply='' notice='' fallback='' c='-'
  if _zh_action "$q"; then print -r -- "$reply";continue
  elif [[ -n $notice ]]; then print -r -- '-';continue;fi
  if _zh_local "$q" || _zh_resolve "$q"; then fallback=$reply
  elif [[ -n $notice ]]; then print -r -- '-';continue;fi
  line=$(_zh_worker "$q" inline "$fallback")
  case "$line" in
    'LOCAL '*) c=${line#LOCAL } ;;
    'TRAIN '*) c=${line#TRAIN } ;;
    'MEM '*) c=${line#*$'\t'}; c=${c%%$'\t'*} ;;
    'BUNDLE '*) c=${line#BUNDLE } ;;
    'NEW '*) c=${line#NEW }; c=${c%%$'\t'*} ;;
    'TOPIC '*|'ATLAS '*|'PROBE '*|'OPS '*|'RSI '*) c=${line#*$'\t'} ;;
  esac
  if [[ "$c" != '-' ]] && _zh_gate_command "$c" && _zh_check "$c"; then print -r -- "$reply"
  else print -r -- '-';fi
done
