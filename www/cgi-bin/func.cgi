#!/bin/sh
# Source: http://isquared.nl/blog/2008/11/01/Bourne-Bash-Shell-CGI-Scripts/

_DEBUG_=

. /mnt/scripts/csrf_check.sh

if [ "${REQUEST_METHOD}" = "POST" ]
then
  case "${CONTENT_LENGTH:-}" in ''|*[!0-9]*) CONTENT_LENGTH=0 ;; esac
  # limit the size of the body read into a shell variable
  [ "$CONTENT_LENGTH" -le 65536 ] || CONTENT_LENGTH=0
  POST_QUERY_STRING=`dd bs=1 count=${CONTENT_LENGTH} 2>/dev/null`
  if [ "${QUERY_STRING}" != "" ]
  then
      QUERY_STRING=${POST_QUERY_STRING}"&"${QUERY_STRING}
  else
      QUERY_STRING=${POST_QUERY_STRING}"&"
  fi
fi

# Never evaluate request data as shell code. A parameter is stored in F_<name>
# (still URL-encoded, as callers expect) only if its name is a plain identifier
# and both its encoded and decoded forms contain nothing but safe characters.
_urldec() {
  case "$1" in
    *[%+]*) printf '%b' "$(printf '%s' "$1" | sed 's/+/ /g; s/%\([0-9A-Fa-f][0-9A-Fa-f]\)/\\x\1/g')" ;;
    *) printf '%s' "$1" ;;
  esac
}

set -f
_IFS=${IFS}; IFS=\&
for _VAR in ${QUERY_STRING}
do
  _NAME=${_VAR%%=*}
  case "$_VAR" in *=*) _VAL=${_VAR#*=} ;; *) _VAL="" ;; esac
  case "$_NAME" in ''|*[!A-Za-z0-9_]*) continue ;; esac
  case "$_VAL" in *[!A-Za-z0-9._%+:,/@-]*) continue ;; esac
  # every "%" must start a two digit escape (callers turn "%" into "\x")
  case "$_VAL" in
    *%*) case "$(printf '%s' "$_VAL" | sed 's/%[0-9A-Fa-f][0-9A-Fa-f]//g')" in *%*) continue ;; esac ;;
  esac
  # the trailing "x" keeps final newlines, which $(...) would drop before the check
  _DEC=$(_urldec "$_VAL"; printf x); _DEC=${_DEC%x}
  case "$_NAME" in
    osdtext|controls) case "$_DEC" in *[!A-Za-z0-9._%:,/@\ -]*) continue ;; esac ;;
    *)                case "$_DEC" in *[!A-Za-z0-9._%+:,/@-]*) continue ;; esac ;;
  esac
  eval "F_${_NAME}=\$_VAL"
done
IFS=${_IFS}
set +f
unset _IFS _VAR _NAME _VAL _DEC
