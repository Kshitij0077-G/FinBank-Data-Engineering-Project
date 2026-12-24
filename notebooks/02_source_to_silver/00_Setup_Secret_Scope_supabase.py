# Databricks notebook source
# Databricks notebook source
# Converted for Supabase Postgres source.
# Security change from instructor version: password, API token, and full connection JSON are not printed.

# =====================================================
# 1. Define Connection Variables (EDIT THESE)
# =====================================================

postgres_host = "your-project-ref.supabase.com"
postgres_port = "5432"
postgres_database = "postgres"


# Secret scope name (will be created if not exists)
secret_scope_name = "banking-scope"

# Secret key name (single secret containing full JSON)
secret_key_name = "postgres-connection-json"


# COMMAND ----------

# =====================================================
# 2. Build JSON Object
# =====================================================
import json
from getpass import getpass

postgres_user = getpass(
    "Enter Supabase Session pooler username (postgres.<project-ref>): "
).strip()

postgres_password = getpass(
    "Enter Supabase database password: "
)

if not postgres_user.startswith("postgres.") or "<" in postgres_user or ">" in postgres_user:
    raise ValueError(
        "Username format is not valid. It must be postgres.<your-project-ref>."
    )

if not postgres_password:
    raise ValueError(
        "Password was empty. Run this cell again and enter the password in the hidden prompt."
    )

connection_config = {
    "host": postgres_host,
    "port": postgres_port,
    "database": postgres_database,
    "user": postgres_user,
    "password": postgres_password,
    "driver": "org.postgresql.Driver",
    "sslmode": "require"
}

connection_json = json.dumps(connection_config)

print("Connection JSON prepared.")
print("Host:", postgres_host)
print("Port:", postgres_port)
print("Database:", postgres_database)
print("Driver:", connection_config["driver"])
print("SSL mode:", connection_config["sslmode"])
print("Password present:", bool(postgres_password))

# COMMAND ----------

# =====================================================
# 3. Get Databricks Workspace API Context
# =====================================================

import requests
import json

ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()

api_url = ctx.apiUrl().getOrElse(None)
api_token = ctx.apiToken().getOrElse(None)

print("API URL available:", bool(api_url))
print("API token available:", bool(api_token))

if not api_url or not api_token:
    raise ValueError(
        "Databricks API URL or token is not available in this notebook context."
    )

DATABRICKS_INSTANCE = api_url.rstrip("/")
DATABRICKS_TOKEN = api_token
scope_name = secret_scope_name
backend_type = "DATABRICKS"

print("Scope name:", scope_name)
print("Backend type:", backend_type)

# COMMAND ----------

# =====================================================
# 4. Create Secret Scope
# =====================================================

import requests
import json

url = f"{DATABRICKS_INSTANCE}/api/2.0/secrets/scopes/create"

headers = {
    "Authorization": f"Bearer {DATABRICKS_TOKEN}",
    "Content-Type": "application/json"
}

payload = {
    "scope": scope_name
}

response = requests.post(
    url,
    headers=headers,
    data=json.dumps(payload),
    timeout=30
)

if response.status_code == 200:
    print(f"Secret scope '{scope_name}' created successfully.")
elif response.status_code == 400 and (
    "already exists" in response.text.lower()
    or "RESOURCE_ALREADY_EXISTS" in response.text
):
    print(f"Secret scope '{scope_name}' already exists. Continuing.")
else:
    print("Failed to create secret scope.")
    print("Status Code:", response.status_code)
    print("Response:", response.text)

# COMMAND ----------

# =====================================================
# 5. Store Postgres Connection Secret
# =====================================================

import requests
import json

scope = secret_scope_name
secret_key = secret_key_name
secret_value = connection_json

url = f"{DATABRICKS_INSTANCE}/api/2.0/secrets/put"

headers = {
    "Authorization": f"Bearer {DATABRICKS_TOKEN}",
    "Content-Type": "application/json"
}

payload = {
    "scope": scope,
    "key": secret_key,
    "string_value": secret_value
}

response = requests.post(
    url,
    headers=headers,
    data=json.dumps(payload),
    timeout=30
)

if response.status_code == 200:
    print(f"Secret '{secret_key}' created successfully in scope '{scope}'.")
else:
    print("Failed to create secret.")
    print("Status:", response.status_code)
    print("Response:", response.text)

# COMMAND ----------

#==========================================================
# Verify secret retrieval without exposing credentials
#==========================================================

import json

try:
    retrieved_json = dbutils.secrets.get(
        scope=secret_scope_name,
        key=secret_key_name
    )

    parsed = json.loads(retrieved_json)

    print("Secret retrieved successfully.")
    print("Keys present:", sorted(parsed.keys()))
    print("Host:", parsed.get("host"))
    print("Port:", parsed.get("port"))
    print("Database:", parsed.get("database"))
    print("Driver:", parsed.get("driver"))
    print("SSL mode:", parsed.get("sslmode"))
    print("User format valid:", str(parsed.get("user", "")).startswith("postgres."))
    print("Password present:", bool(parsed.get("password")))

except Exception as e:
    print("Secret verification failed:")
    print(str(e))

# COMMAND ----------

#Clear credential variables from notebook memory

for _name in [
    "postgres_user",
    "postgres_password",
    "connection_config",
    "connection_json",
    "secret_value",
    "retrieved_json",
    "parsed",
    "api_token",
    "DATABRICKS_TOKEN",
    "headers",
    "payload"
]:
    globals().pop(_name, None)

print("Credential variables cleared from notebook session.")

# COMMAND ----------

# =====================================================
# 8. Gmail API Key Secret
# Password is entered through hidden prompt.
# Do not type the real app password in this notebook.
# =====================================================

from getpass import getpass
import json
import requests

secret_scope_name = "banking-scope"
secret_key = "gmail_api_key"

gmail_api_key_value = getpass(
    "Enter Gmail app password for Databricks FinBank: "
).replace(" ", "").strip()

if len(gmail_api_key_value) != 16:
    raise ValueError(
        f"Gmail app password length should be 16 after removing spaces. "
        f"Current length: {len(gmail_api_key_value)}"
    )

ctx = dbutils.notebook.entry_point.getDbutils().notebook().getContext()
api_url = ctx.apiUrl().getOrElse(None)
api_token = ctx.apiToken().getOrElse(None)

if not api_url or not api_token:
    raise ValueError("Databricks API URL or token is not available in this notebook context.")

url = f"{api_url.rstrip('/')}/api/2.0/secrets/put"

headers = {
    "Authorization": f"Bearer {api_token}",
    "Content-Type": "application/json"
}

payload = {
    "scope": secret_scope_name,
    "key": secret_key,
    "string_value": gmail_api_key_value
}

response = requests.post(
    url,
    headers=headers,
    data=json.dumps(payload),
    timeout=30
)

if response.status_code != 200:
    raise RuntimeError(
        f"Failed to store secret. Status: {response.status_code}, "
        f"Response: {response.text}"
    )

retrieved_password = dbutils.secrets.get(
    scope=secret_scope_name,
    key=secret_key
)

print(f"Secret '{secret_key}' created successfully in scope '{secret_scope_name}'.")
print("Retrieved secret length:", len(retrieved_password))
print("Retrieved secret matches entered password:", retrieved_password == gmail_api_key_value)

for _name in [
    "gmail_api_key_value",
    "retrieved_password",
    "api_token",
    "headers",
    "payload"
]:
    globals().pop(_name, None)
