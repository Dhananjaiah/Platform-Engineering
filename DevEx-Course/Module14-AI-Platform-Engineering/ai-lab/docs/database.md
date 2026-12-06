# Ask for a database
Create a Database object with a size of small or medium. The platform makes the Postgres deployment, the service and the credentials.
The connection details are in a secret named after your database with the suffix -credentials. Your pods read it as environment variables.
Example: kubectl apply -f cart-db.yaml
Also known as: postgres, sql, data store, connection details
