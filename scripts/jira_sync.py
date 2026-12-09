
import os
import re
import json
import base64
import urllib.request
import urllib.error


# Obtener los datos del evento push
with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as file:
    event = json.load(file)

branch = os.environ["GITHUB_REF_NAME"]
commit = event.get("head_commit") or {}

message = commit.get("message", "")
author = commit.get("author", {}).get("name", "Desconocido")
commit_url = commit.get("url", "")


# Detectar la clave del ticket
pattern = r"\b[A-Z][A-Z0-9]+-\d+\b"

match = re.search(pattern, branch)

if not match:
    match = re.search(pattern, message)

if not match:
    print("No se encontro una clave de Jira.")
    print("Pipeline finalizado correctamente sin modificar tickets.")
    exit(0)

issue_key = match.group()

print(f"Ticket detectado: {issue_key}")


# Obtener configuracion desde GitHub Secrets
required = [
    "JIRA_BASE_URL",
    "JIRA_EMAIL",
    "JIRA_API_TOKEN",
    "JIRA_REVIEWER_ACCOUNT_ID",
    "JIRA_REVIEWER_FIELD_ID"
]

for name in required:
    if not os.environ.get(name):
        raise SystemExit(f"Falta configurar el secret: {name}")

base_url = os.environ["JIRA_BASE_URL"].rstrip("/")
email = os.environ["JIRA_EMAIL"]
token = os.environ["JIRA_API_TOKEN"]

reviewer_id = os.environ["JIRA_REVIEWER_ACCOUNT_ID"].strip()
field_id = os.environ["JIRA_REVIEWER_FIELD_ID"].strip()


# Preparar autenticacion
credentials = f"{email}:{token}"
auth = base64.b64encode(credentials.encode()).decode()

headers = {
    "Authorization": f"Basic {auth}",
    "Accept": "application/json",
    "Content-Type": "application/json"
}


#Funcion para realizar peticiones a Jira

def jira_request(method, endpoint, data=None):
    body = None

    if data is not None:
        body = json.dumps(data).encode("utf-8")

    request = urllib.request.Request(
        base_url + "/rest/api/3" + endpoint,
        data=body,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = response.read()

            if result:
                return json.loads(result)

            return {}

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")

        for name in required:
            value = os.environ.get(name)
            if value:
                details = details.replace(value, "***")

        details = details.replace(auth, "***")

        print(f"Detalle del error: {details}")

        raise SystemExit(
            f"Error de Jira: HTTP {error.code} en {method} {endpoint}"
        )

    except urllib.error.URLError:
        raise SystemExit("No fue posible conectar con Jira.")




# Consultar ticket y estado actual
endpoint = f"/issue/{issue_key}"

issue = jira_request("GET", endpoint)

current_status = issue["fields"]["status"]["name"]

print(f"Estado actual: {current_status}")


# Buscar la transicion hacia Code Review
transition_id = None

if current_status.lower() != "code review":
    transitions = jira_request(
        "GET",
        endpoint + "/transitions"
    )

    for transition in transitions["transitions"]:
        if transition["to"]["name"].lower() == "code review":
            transition_id = transition["id"]
            break

    if transition_id is None:
        raise SystemExit("No existe una transicion hacia Code Review.")


# Crear comentario con los datos del commit
lines = [
    "Commit registrado automaticamente desde GitHub",
    f"Autor: {author}",
    f"Rama: {branch}",
    f"Mensaje: {message}",
    f"Enlace: {commit_url}"
]

comment = {
    "body": {
        "type": "doc",
        "version": 1,
        "content": [
            {
                "type": "paragraph",
                "content": [
                    {
                        "type": "text",
                        "text": line
                    }
                ]
            }
            for line in lines
        ]
    }
}

jira_request("POST", endpoint + "/comment", comment)

print("Comentario agregado correctamente.")


# Cambiar el estado del ticket
if transition_id is not None:
    jira_request(
        "POST",
        endpoint + "/transitions",
        {
            "transition": {
                "id": transition_id
            }
        }
    )

    print("Ticket movido a Code Review.")
else:
    print("El ticket ya se encuentra en Code Review.")


# Asignar el campo Code Reviewer
jira_request(
    "PUT",
    endpoint,
    {
        "fields": {
            field_id: {
                "accountId": reviewer_id
            }
        }
    }
)

print("Code Reviewer asignado correctamente.")
print("Automatizacion completada exitosamente.")
