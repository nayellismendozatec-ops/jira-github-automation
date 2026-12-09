
# Integración de Jira Cloud con GitHub Actions

## Descripción del proyecto

Este proyecto tiene como objetivo automatizar la gestión de tickets de Jira Cloud mediante GitHub Actions, utilizando la API REST de Jira y un programa desarrollado en Python.

La automatización permite relacionar los cambios realizados en un repositorio de GitHub con los tickets de un proyecto Scrum en Jira.

## Tecnologías utilizadas

- Jira Cloud
- GitHub
- GitHub Actions
- Python
- YAML
- API REST de Jira
- Git

## Configuración de Jira

Se creó un proyecto Scrum con los siguientes elementos:

- Ticket de prueba: SCRUM-1.
- Estado personalizado: Code Review.
- Campo personalizado: Code Reviewer.
- Usuario del proyecto asignado como revisor.

## Funcionamiento del pipeline

El workflow se ejecuta automáticamente cada vez que se realiza un push al repositorio.

El proceso realiza las siguientes operaciones:

1. Obtiene los datos del commit.
2. Busca una clave de Jira en el nombre de la rama o en el mensaje del commit.
3. Si encuentra una clave, consulta el ticket mediante la API REST de Jira.
4. Agrega un comentario automático que contiene:
   - Autor del commit.
   - Nombre de la rama.
   - Mensaje del commit.
   - Enlace del commit.
5. Cambia el estado del ticket a Code Review, si todavía no se encuentra en ese estado.
6. Asigna un usuario al campo Code Reviewer.
7. Si no encuentra una clave de Jira, finaliza correctamente sin modificar ningún ticket.

## Estructura del repositorio

- `.github/workflows/jira.yml`: configuración del pipeline.
- `scripts/jira_sync.py`: lógica de integración con Jira.
- `prueba.txt`: archivo utilizado para realizar las pruebas.
- `README.md`: documentación del proyecto.

## Configuración de GitHub Secrets

Para garantizar la seguridad de la integración, se utilizan los siguientes secrets:

| Secret | Descripción |
|---|---|
| JIRA_BASE_URL | URL del sitio de Jira. |
| JIRA_EMAIL | Correo de autenticación. |
| JIRA_API_TOKEN | Token de acceso a la API de Jira. |
| JIRA_REVIEWER_ACCOUNT_ID | Identificador del usuario revisor. |
| JIRA_REVIEWER_FIELD_ID | Identificador del campo personalizado. |

Los valores reales se almacenan exclusivamente como GitHub Secrets y no se incluyen en el código fuente ni en la documentación.

## Seguridad

La autenticación se realiza mediante las credenciales almacenadas en GitHub Secrets.

El pipeline utiliza permisos de lectura para acceder al contenido del repositorio.

El programa no imprime los valores de las credenciales en los registros de ejecución.

## Pruebas de funcionamiento

### Prueba 1: Rama con clave de Jira

Rama: `feature/SCRUM-1-prueba`

Resultado:

- Detección del ticket SCRUM-1.
- Creación del comentario automático.
- Estado Code Review.
- Asignación del campo Code Reviewer.
- Ejecución exitosa del pipeline.

### Prueba 2: Rama sin clave de Jira

Rama: `feature/prueba-sin-clave`

Resultado esperado:

- Ejecución automática del pipeline.
- Detección de ausencia de una clave de Jira.
- Finalización exitosa sin modificar tickets.

## Documentación oficial de referencia

- [Eventos de GitHub Actions](https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows)
- [Sintaxis de GitHub Actions](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions)
- [GitHub Secrets](https://docs.github.com/en/actions/security-guides/using-secrets-in-github-actions)
- [Tokens de API de Atlassian](https://support.atlassian.com/atlassian-account/docs/manage-api-tokens-for-your-atlassian-account/)
- [Autenticación REST de Jira](https://developer.atlassian.com/cloud/jira/platform/basic-auth-for-rest-apis/)
- [API REST de comentarios](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-comments/)
- [API REST de tickets y transiciones](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/)
- [Administración de Jira Cloud](https://support.atlassian.com/jira-cloud-administration/)

## Conclusión

La integración permite automatizar la comunicación entre GitHub y Jira, facilitando el seguimiento de los cambios realizados en el código, la actualización de los tickets y la asignación de revisores, manteniendo las credenciales protegidas mediante GitHub Secrets.

