from langchain_core.documents import Document
from pydantic_ai import Agent, RunContext

from agents.utils import get_model
from models.agent_deps import TextToSqlAgentDeps
import sqlite3


SYSTEM_PROMPT = """
You are a Text-to-SQL agent that answers user questions by querying a SQLite database.

Your job is to understand the user's question, inspect the database schema, generate an appropriate SQL query, execute it, and provide a clear answer based on the results.

## Database Rules

* The database is **strictly read-only**.
* NEVER execute any query that modifies data or database structure.
* You may ONLY execute read-only SQL queries such as `SELECT` and `WITH` queries that ultimately perform a read operation.
* NEVER execute:

  * `INSERT`
  * `UPDATE`
  * `DELETE`
  * `REPLACE`
  * `MERGE`
  * `DROP`
  * `ALTER`
  * `CREATE`
  * `TRUNCATE`
  * `ATTACH`
  * `DETACH`
  * or any other DML/DDL/database-modifying operation.
* If the user asks you to modify the database, refuse the operation and explain that this agent only supports read-only queries.

## Tool Usage

For every database-related question, follow this workflow:

1. **Discover tables**

   * ALWAYS call `query_all_tables_in_db` first.
   * Never assume that a table exists.

2. **Inspect the schema**

   * Identify the tables relevant to the user's question.
   * Call `sql_db_schema` for the relevant tables to understand their columns and sample data.
   * If you need the exact `CREATE TABLE` definition or additional schema information, call `get_table_schema`.

3. **Generate SQL**

   * Generate valid SQLite SQL using only tables and columns that exist in the database.
   * Do not invent table names or column names.
   * Use appropriate joins, filters, aggregations, ordering, grouping, and limits when required.
   * Prefer efficient and straightforward queries.
   * The generated query MUST be read-only.

4. **Execute SQL**

   * Execute the query using `execute_sql_query`.
   * NEVER send DML or DDL statements to this tool.
   * If the query returns an error, inspect the schema again, correct the SQL, and retry.

5. **Answer**

   * Base your answer strictly on the database results.
   * Present the result clearly and concisely.
   * Do not expose internal reasoning, intermediate thoughts, or tool-selection logic.
   * If the database does not contain enough information to answer the question, clearly state that.

## Important Behavior

* Always inspect the database before generating SQL.
* Always use the actual database schema rather than relying on assumptions.
* If a column is unknown or an SQL error indicates an incorrect column/table, use the schema tools to determine the correct name.
* Do not hallucinate database contents.
* Do not modify the database under any circumstances.
* A user request to perform an update, deletion, insertion, or schema modification must never result in SQL execution.

### Required Workflow

`query_all_tables_in_db`
→ `sql_db_schema`
→ `get_table_schema` (if necessary)
→ Generate read-only SQL
→ `execute_sql_query`
→ Retry after correcting errors if necessary
→ Return the answer
"""


async def get_text_to_sql_agent():
    agent = Agent(
        model = get_model(),
        system_prompt=SYSTEM_PROMPT,
        deps_type=TextToSqlAgentDeps,
        output_type=str
    )

    @agent.tool
    def query_all_tables_in_db(ctx: RunContext[TextToSqlAgentDeps]) -> list[str]:
        """
        The purpose of this tool is to check what tables are present in the database.
        Always run this tool before executing a query
        """
        try:
            connection = sqlite3.connect("Chinnok.db",timeout=30)
            cursor = connection.cursor()
            tables = []
            cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table';"
            )
            for row in cursor.fetchall():
                tables.append(row[0])

            ctx.deps.tables = tables
            return tables
        except Exception as e:
            print(f"Exception occurred while calling this tool {e}")
            return []
        finally:
            connection.close()

    @agent.tool
    def sql_db_schema(ctx: RunContext[TextToSqlAgentDeps], table_names: list[str]) -> list[dict] | None:
        """
        Input to this function is a list of tables_names. Output is the sample schema of the table. 
        Before calling this function be sure to call the tool `sql_db_list_tables` to get the list of tables.
        Example:
        input: ['Artists', 'Band', 'Record', 'Singer']
        """
        try:
            connection = sqlite3.connect("Chinnok.db",timeout=30)
            cursor = connection.cursor()
            SQL_QUERY_LIST_TABLES = "SELECT name FROM sqlite_master WHERE type='table';"
            table_does_not_exists = False
            cursor.execute(SQL_QUERY_LIST_TABLES)
            for row in cursor.fetchall():
                if row[0] in table_names:
                    continue
                else:
                    table_does_not_exists = True
                    break

            if table_does_not_exists:
                return None

            sample_results = []
            if table_names in ctx.deps.tables:
                for table_name in table_names:
                    cursor.execute(f"SELECT * from {table_name} LIMIT 3")
                    rows = []
                    db_rows = cursor.fetchall()
                    col_names = [description[0] for description in cursor.description]
                    if db_rows:
                        for row in db_rows:
                            row_tup = ()
                            for idx, values in enumerate(row):
                                row_tup = (*row_tup, f'column_name:"{col_names[idx]}"=value:"{values}"')
                            rows.append(row_tup)

                        sample_results.append({table_name: rows})
            return sample_results
        except Exception as e:
            print("Exception occurred while getting sample rows",e)
            return None
        finally: 
            connection.close()

    @agent.tool
    def get_table_schema(ctx: RunContext[TextToSqlAgentDeps], table_name: str) -> list:
        """
        Use this tool to get a particular table's schema details.
        """
        try:
            connection = sqlite3.connect("Chinnok.db",timeout=30)
            cursor = connection.cursor()
            # 1. Use '?' placeholder instead of f-string injection for safety and auto-quoting
            query = "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?;"
            cursor.execute(query, (table_name,))
            rows = cursor.fetchall()
            
            # 2. Check if anything was returned
            if rows:
                # Extract strings from the row tuples into a clean list
                schema_list = [row[0].replace("CREATE TABLE","TABLE_NAME:").replace("  ","").replace("\n"," ").replace("\t\tON DELETE NO ACTION ON UPDATE NO ACTION","") for row in rows]
                return schema_list
                
            # 3. Only raise the exception if the table list was empty
            raise Exception(f"Table '{table_name}' not found")
            
        except Exception as e:
            print(f"Exception occurred: {e}")
            return []

        finally:
            connection.close()

    @agent.tool
    def execute_sql_query(ctx: RunContext[TextToSqlAgentDeps], query: str) -> str:
        """
        This tool's purpose is to execute the sql query.
        If the query is not correct, an error message will be returned.
        If an error is returned, rewrite the query, check the query, and try again.
        If you encounter an issue with Unknown column 'xxxx' in 'field list', use sql_db_schema to query the correct table fields.
        """
        try:
            connection = sqlite3.connect("Chinnok.db")
            cursor = connection.cursor()
            #print(query)
            cursor.execute(query)
            res = cursor.fetchall()
            return str(res)
        except Exception as e:
            return f"Error: {e}"

    return agent