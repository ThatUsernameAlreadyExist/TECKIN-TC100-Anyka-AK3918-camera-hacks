# Sourced by CGI scripts: reject requests started by another web site.
# Requests without Sec-Fetch-Site, Origin and Referer (curl, scripts) still pass;
# they need the password anyway.
_csrf_deny() {
  echo "Status: 403 Forbidden"
  echo "Content-type: text/plain"
  echo ""
  echo "cross-site request refused"
  exit 0
}

case "${HTTP_SEC_FETCH_SITE:-}" in ''|same-origin|none) ;; *) _csrf_deny ;; esac

_host=${HTTP_HOST:-}; _host=${_host%:443}; _host=${_host%:80}
for _h in "${HTTP_ORIGIN:-}" "${HTTP_REFERER:-}"; do
  [ -n "$_h" ] || continue
  _h=${_h#*://}; _h=${_h%%/*}; _h=${_h%:443}; _h=${_h%:80}
  [ "$_h" = "$_host" ] || _csrf_deny
done
unset _h _host
