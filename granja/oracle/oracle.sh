#!/usr/bin/env bash
# Las computadoras de Oracle de la granja. Se corre en Cloud Shell (la terminal de la consola de Oracle), con la red en «Public Network»:
#   curl -fsSL https://raw.githubusercontent.com/alfredoxee4/granja-de-renders/main/granja/oracle/oracle.sh -o oracle.sh
#   bash oracle.sh preparar            la red, el deposito y sus dos enlaces (una sola vez). Ensena el de LEER, que va en granja/oracle/deposito.txt
#   bash oracle.sh encender [E5:12:1 E5b:16:2 E5p:12:3 ...]   crea las que falten, familia:nucleos:zona[:cual], en ese orden, y se detiene cuando la
#                                      cuenta dice que ya no deja mas. Con «b» es de rafaga (cobra 1/8 de los nucleos y los usa todos hasta 1 hora
#                                      seguida); con «p», interrumpible (mitad de precio, Oracle puede quitarla)
#   bash oracle.sh ver                 cuales hay, y cuales ya se reportaron en el deposito
#   bash oracle.sh apagar | prender    las apaga (dejan de gastar) o las vuelve a encender
#   bash oracle.sh borrar              quita las maquinas, la red y el deposito; solo toca lo que se llama «granja»
set -uo pipefail
C=${OCI_TENANCY:?Esto se corre dentro de Cloud Shell de Oracle}; R=${OCI_REGION:-us-phoenix-1}; G=$HOME/granja; VENCE=2027-01-03T06:59:00Z; REPO=https://github.com/alfredoxee4/granja-de-renders
mkdir -p "$G"; chmod 700 "$G"
o() { oci "$@" --raw-output 2>> "$G/errores.txt"; }
red() { V=$(o network vcn list -c "$C" --display-name granja --lifecycle-state AVAILABLE --query 'data[0].id'); [ -n "$V" ] && S=$(o network subnet list -c "$C" --vcn-id "$V" --display-name granja --query 'data[0].id'); }
maquinas() { oci compute instance list -c "$C" --all --query 'data[?starts_with("display-name", `granja-`) && "lifecycle-state"!=`TERMINATED` && "lifecycle-state"!=`TERMINATING`].["display-name","lifecycle-state",shape,"shape-config".ocpus,id]' --output json 2>> "$G/errores.txt" | jq -r '.[]? | map(tostring) | join(" ")'; }

preparar() {
  red
  if [ -z "$V" ]; then V=$(o network vcn create -c "$C" --cidr-block 10.77.0.0/16 --display-name granja --wait-for-state AVAILABLE --query data.id); fi
  I=$(o network internet-gateway list -c "$C" --vcn-id "$V" --query 'data[0].id'); [ -n "$I" ] || I=$(o network internet-gateway create -c "$C" --vcn-id "$V" --is-enabled true --display-name granja --wait-for-state AVAILABLE --query data.id)
  # Salen a internet, pero nada puede entrar: no hay ninguna puerta abierta
  o network route-table update --rt-id "$(o network vcn get --vcn-id "$V" --query 'data."default-route-table-id"')" --route-rules "[{\"destination\":\"0.0.0.0/0\",\"destinationType\":\"CIDR_BLOCK\",\"networkEntityId\":\"$I\"}]" --force > /dev/null
  o network security-list update --security-list-id "$(o network vcn get --vcn-id "$V" --query 'data."default-security-list-id"')" --ingress-security-rules '[]' --force > /dev/null
  [ -n "${S:-}" ] || S=$(o network subnet create -c "$C" --vcn-id "$V" --cidr-block 10.77.0.0/20 --display-name granja --wait-for-state AVAILABLE --query data.id)
  oci os bucket get -bn granja > /dev/null 2>&1 || o os bucket create -c "$C" --name granja > /dev/null
  # Dos enlaces que solo sirven para este deposito y vencen solos. El de SUBIR se queda aqui y dentro de las maquinas
  enlace() { [ -s "$G/$1" ] || { U=$(o os preauth-request create -bn granja --name "$1" --access-type "$2" ${3:+--bucket-listing-action $3} --time-expires "$VENCE" --query 'data."access-uri"'); [ -n "$U" ] && (umask 077; echo "https://objectstorage.$R.oraclecloud.com$U" > "$G/$1"); }; }
  enlace subir AnyObjectWrite; enlace leer AnyObjectRead ListObjects
  echo hola | curl -fsS -X PUT --data-binary @- "$(cat "$G/subir")prueba/hola" && curl -fsS "$(cat "$G/leer")?prefix=prueba/" && echo && echo "Red: ${S:+lista}  Enlace de LEER (va en granja/oracle/deposito.txt):" && cat "$G/leer"
}

una() {   # una NOMBRE ZONA FORMA NUCLEOS CLASE       devuelve 1 si la cuenta ya no deja crear mas
  local IMG DATOS="$G/$1.sh" r FLEX=(); IMG=$(o compute image list -c "$C" --operating-system 'Canonical Ubuntu' --operating-system-version 24.04 --shape "$3" --sort-by TIMECREATED --sort-order DESC --query 'data[0].id')
  [ -n "$IMG" ] || { echo "$1: $3 no tiene Ubuntu 24.04"; return 0; }
  case $3 in *Flex) FLEX=(--shape-config "{\"ocpus\":$4,\"memoryInGBs\":$(($4 * 3 / 2 + 4))$([ "$5" = b ] && echo ',"baselineOcpuUtilization":"BASELINE_1_8"')}") ;; esac
  [ "$5" = p ] && FLEX+=(--preemptible-instance-config '{"preemptionAction":{"type":"TERMINATE","preserveBootVolume":false}}')
  # El arranque solo deja el programa y lo suelta aparte: instalar paquetes reinicia servicios, y uno de ellos es el propio arranque
  (umask 077; cat > "$DATOS" <<X
#!/bin/bash
(umask 077; printf 'GRANJA_SUBIR=%s\nGRANJA_LEER=%s\nGRANJA_NOMBRE=%s\n' '$(cat "$G/subir")' '$(cat "$G/leer")' '$1' > /etc/granja.env)
cat > /root/arranque.sh <<'Y'
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_SUSPEND=1 HOME=/root; exec >> /var/log/granja.log 2>&1
aviso() { echo "granja: \$*"; echo "granja: \$*" > /dev/ttyS0 2> /dev/null || true; }
aviso empieza
# Las actualizaciones automaticas se quedan varios minutos con el candado de apt al nacer la maquina
systemctl stop unattended-upgrades apt-daily.timer apt-daily-upgrade.timer apt-daily.service apt-daily-upgrade.service
# Y needrestart reinicia todo servicio que use una libreria recien actualizada: tambien el de la granja, a mitad de un cuadro
mkdir -p /etc/needrestart/conf.d; echo '\$nrconf{restart} = "l";' > /etc/needrestart/conf.d/granja.conf
for i in 1 2 3 4 5 6; do apt-get -o DPkg::Lock::Timeout=300 update -qq && apt-get -o DPkg::Lock::Timeout=300 install -y -qq git curl python3-pip > /dev/null && break; sleep 10; done
mkdir -p /opt/granja; for i in 1 2 3 4 5 6; do git clone -q $REPO /opt/granja/repo && break; sleep 10; done
if bash /opt/granja/repo/granja/oracle/instalar.sh; then aviso lista; else aviso "FALLO al instalar"; tail -n 15 /var/log/granja.log > /dev/ttyS0 2> /dev/null || true; fi
Y
systemd-run --no-block --unit=granja-arranque bash /root/arranque.sh
X
  )
  r=$(oci compute instance launch -c "$C" --availability-domain "$2" --shape "$3" "${FLEX[@]}" --image-id "$IMG" --subnet-id "$S" --assign-public-ip true --display-name "$1" --user-data-file "$DATOS" \
      --boot-volume-size-in-gbs 50 --query 'data."lifecycle-state"' --raw-output 2>&1) && { rm -f "$DATOS"; echo "$1: encendiendo $3 con $4 nucleos"; return 0; }
  rm -f "$DATOS"; echo "$1 $3 $4: $r" >> "$G/errores.txt"; echo "$1: no se pudo, $(echo "$r" | sed -n 's/.*"message": "\([^"]*\)".*/\1/p' | head -1 | cut -c1-150)"
  case $r in *LimitExceeded*|*QuotaExceeded*) return 1 ;; esac; return 0
}

encender() {
  red; [ -n "${S:-}" ] && [ -s "$G/subir" ] || { echo "Primero: bash oracle.sh preparar"; return 1; }
  local HAY ZONAS x f n z k c forma nombre; HAY=" $(maquinas | cut -d' ' -f1 | tr '\n' ' ')"; mapfile -t ZONAS < <(oci iam availability-domain list --query 'data[].name' --output json | jq -r '.[]')
  for x in ${@:-E5:12:1}; do
    IFS=: read -r f n z k <<< "$x"; c=; case $f in *b) c=b ;; *p) c=p ;; esac
    case ${f%[bp]} in E5) forma=VM.Standard.E5.Flex ;; E3) forma=VM.Standard.E3.Flex ;; S3) forma=VM.Standard3.Flex ;; *) echo "No conozco la familia $f"; continue ;; esac
    nombre="granja-z$z-${f,,}${k:+-$k}"
    case "$HAY" in *" $nombre "*) echo "$nombre: ya estaba"; continue ;; esac
    una "$nombre" "${ZONAS[$((z - 1))]}" "$forma" "$n" "$c" || { echo "Hasta aqui deja la cuenta"; break; }
  done
}

ver() { maquinas | sort | awk '{print $1, $2, $3, $4; if($2=="RUNNING") {n++; t+=$4}} END{print n+0, "encendidas,", t+0, "nucleos"}'; echo "Reportadas en el deposito:"; curl -fsS "$(cat "$G/leer")?prefix=vivas/" | jq -r '.objects[].name' | sed 's|vivas/||' | tr '\n' ' '; echo; }
a_todas() { maquinas | awk -v e="$2" '$2==e {print $5}' | xargs -r -P 8 -I{} oci compute instance action --action "$1" --instance-id {} --query 'data.["display-name","lifecycle-state"]' --output json | jq -r '.? // empty' 2> /dev/null | tr -d '[]\n,"' ; echo; }
borrar() {
  maquinas | awk '{print $5}' | xargs -r -P 8 -I{} oci compute instance terminate --instance-id {} --preserve-boot-volume false --force --wait-for-state SUCCEEDED > /dev/null
  oci os object bulk-delete -bn granja --force > /dev/null; for p in $(oci os preauth-request list -bn granja --all --query 'data[].id' --output json | jq -r '.[]?'); do oci os preauth-request delete -bn granja --par-id "$p" --force; done; oci os bucket delete -bn granja --force
  red; oci network subnet delete --subnet-id "$S" --force --wait-for-state TERMINATED > /dev/null; o network route-table update --rt-id "$(o network vcn get --vcn-id "$V" --query 'data."default-route-table-id"')" --route-rules '[]' --force > /dev/null
  oci network internet-gateway delete --ig-id "$(o network internet-gateway list -c "$C" --vcn-id "$V" --query 'data[0].id')" --force --wait-for-state TERMINATED > /dev/null; oci network vcn delete --vcn-id "$V" --force; local Q; Q=$(maquinas); [ -z "$Q" ] && { rm -rf "$G"; echo "Borrado todo lo de la granja"; } || { echo "OJO, siguen vivas (y gastando):"; echo "$Q"; }
}
orden=${1:-ver}; shift || true
case $orden in preparar|ver|borrar) $orden ;; encender) encender "$@" ;; apagar) a_todas STOP RUNNING ;; prender) a_todas START STOPPED ;; *) sed -n '2,10p' "$0" ;; esac
