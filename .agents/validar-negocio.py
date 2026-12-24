import json
import re
import sys

# Elimina comentarios (/* ... */, // ...) y contenido de cadenas ("...")
# conservando las comillas para que `throw new Exception("...")` siga coincidiendo.
PATRON_COMENTARIOS_Y_CADENAS = re.compile(
    r"//[^\n]*|/\*[\s\S]*?\*/|\"(?:\\.|[^\"\\])*\""
)

REGLAS = [
    (
        re.compile(r"catch\s*\([^)]*\)\s*\{\s*\}"),
        "Bloque catch vacío detectado.",
    ),
    (
        re.compile(r"throw\s+new\s+Exception\s*\("),
        'Uso prohibido de throw new Exception("..."). Usa una excepción de dominio.',
    ),
    (
        re.compile(r"catch\s*\([^)]*\bThrowable\b[^)]*\)"),
        "Captura indiscriminada de Throwable detectada.",
    ),
    (
        re.compile(r"catch\s*\([^)]*\bError\b[^)]*\)"),
        "Captura indiscriminada de Error detectada.",
    ),
]

HERRAMIENTAS_EDICION = {
    "write_file",
    "edit_file",
    "replace_file_content",
    "write_to_file",
    "write",
    "edit",
    "strreplace",
    "multiedit",
}


def limpiar_java(codigo):
    """Elimina comentarios y texto literal de cadenas para evitar falsos positivos."""
    def reemplazar(match):
        texto = match.group(0)
        if texto.startswith('"'):
            return '""'
        return " "

    return PATRON_COMENTARIOS_Y_CADENAS.sub(reemplazar, codigo)


def extraer_de_dict_args(args):
    ruta = str(
        args.get("Path")
        or args.get("TargetFile")
        or args.get("file_path")
        or args.get("path")
        or ""
    )
    fragmentos = []
    for clave in ("Content", "Replacement", "CodeContent", "ReplacementContent", "content", "new_string", "new_str"):
        valor = args.get(clave)
        if isinstance(valor, str):
            fragmentos.append(valor)
    edits = args.get("Edits") or args.get("edits")
    if isinstance(edits, list):
        for edit in edits:
            if isinstance(edit, dict):
                for clave in ("Replacement", "new_string", "content"):
                    valor = edit.get(clave)
                    if isinstance(valor, str):
                        fragmentos.append(valor)
    return ruta, "\n".join(fragmentos)


def analizar_payload(payload):
    """Devuelve (plataforma, es_edicion, ruta, codigo)."""
    # Formato nativo Antigravity: hookEventName / toolCall / toolCall.args
    if "toolCall" in payload or "hookEventName" in payload:
        tool_call = payload.get("toolCall")
        if isinstance(tool_call, dict):
            nombre = str(tool_call.get("name") or "").lower()
            args = tool_call.get("args")
            es_edicion = nombre in HERRAMIENTAS_EDICION
            if isinstance(args, dict):
                ruta, codigo = extraer_de_dict_args(args)
                return "antigravity", es_edicion, ruta, codigo
        return "antigravity", False, "", ""

    # Formato nativo Cursor: hook_event_name / tool_name / tool_input
    if "hook_event_name" in payload or "tool_input" in payload:
        evento = str(payload.get("hook_event_name") or "").lower()
        nombre = str(payload.get("tool_name") or "").lower()
        tool_input = payload.get("tool_input")
        if evento == "beforeshellexecution" or nombre in {"shell", "bash", "run_command"}:
            return "cursor", False, "", ""
        es_edicion = nombre in HERRAMIENTAS_EDICION or evento in {"pretooluse"}
        if isinstance(tool_input, dict):
            ruta, codigo = extraer_de_dict_args(tool_input)
            return "cursor", es_edicion, ruta, codigo
        if isinstance(tool_input, str):
            return "cursor", es_edicion, "", tool_input
        return "cursor", es_edicion, "", ""

    return "desconocida", False, "", ""


def responder(plataforma, permitido, mensaje=""):
    if plataforma == "cursor":
        salida = (
            {"permission": "allow"}
            if permitido
            else {
                "permission": "deny",
                "user_message": mensaje,
                "agent_message": mensaje,
            }
        )
    else:
        salida = (
            {"decision": "allow"}
            if permitido
            else {"decision": "deny", "reason": mensaje}
        )
    print(json.dumps(salida, ensure_ascii=False))


def main():
    raw = sys.stdin.read().strip()
    if not raw:
        responder("antigravity", True)
        return

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        responder("antigravity", True)
        return

    if not isinstance(payload, dict):
        responder("antigravity", True)
        return

    plataforma, es_edicion, ruta, codigo = analizar_payload(payload)

    # Si no es una edición de archivo Java, no bloquear.
    if not es_edicion:
        responder(plataforma, True)
        return

    # Si es una edición y no se puede determinar la ruta del archivo, bloquear por seguridad.
    if not ruta.strip():
        responder(
            plataforma,
            False,
            "No se pudo identificar el archivo para validar las reglas de excepciones.",
        )
        return

    # Si se detecta edición sobre un archivo .java sin contenido extraíble, bloquear por seguridad.
    if ruta.lower().endswith(".java") and not codigo.strip():
        responder(
            plataforma,
            False,
            "No se pudo extraer el contenido del archivo Java para validar las reglas de excepciones.",
        )
        return

    # Si hay ruta explícita y no es .java, permitir.
    if ruta and not ruta.lower().endswith(".java"):
        responder(plataforma, True)
        return

    codigo_limpio = limpiar_java(codigo)
    hallazgos = [msg for patron, msg in REGLAS if patron.search(codigo_limpio)]
    if hallazgos:
        motivo = "Validación de excepciones Java bloqueada: " + " | ".join(hallazgos)
        responder(plataforma, False, motivo)
        return

    responder(plataforma, True)


if __name__ == "__main__":
    main()
